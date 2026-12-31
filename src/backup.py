import sqlite3
import shutil
import tempfile
import zipfile

from datetime import datetime
from pathlib import Path, PurePosixPath
from PySide6.QtGui import QImage

from database import (
    get_database_path, 
    get_connection,
    SCHEMA_VERSION
)
from photo_repository import get_photos_directory
from settings import get_backup_directory
from restore_journal import (
    read_restore_journal, write_restore_journal, clear_restore_journal,
)


def require_backup_directory() -> Path:
    """
    Return the configured backup directory.

    Create the default directory when necessary, but do not
    silently replace an unavailable custom location.
    """
    from settings import (
        get_backup_directory,
        get_default_backup_directory,
    )

    directory = get_backup_directory()
    default_directory = get_default_backup_directory()

    if directory == default_directory:
        directory.mkdir(parents=True, exist_ok=True)

    if not directory.is_dir():
        raise FileNotFoundError(
            f"The configured backup directory is unavailable:\n{directory}"
        )

    return directory


def create_backup(destination: Path) -> None:
    """
    Create a ZIP backup containing the SQLite database and photographs.

    The SQLite backup API creates a consistent database snapshot.
    Photograph files are included using relative paths.
    """
    destination = Path(destination)

    if destination.exists():
        raise FileExistsError(
            f"Backup already exists: {destination}"
        )

    # Use a temporary directory so intermediate database files
    # are removed automatically, including after an error.
    with tempfile.TemporaryDirectory() as temporary_directory:
        snapshot_path = Path(temporary_directory) / "myco.db"

        source_connection = get_connection()
        snapshot_connection = sqlite3.connect(snapshot_path)

        try:
            source_connection.backup(snapshot_connection)

        finally:
            snapshot_connection.close()
            source_connection.close()

        # Validate the snapshot and explicitly close the connection.
        # A sqlite3 connection context manager does not close the connection.
        connection = sqlite3.connect(snapshot_path)

        try:
            result = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            if result != "ok":
                raise RuntimeError(
                    f"Database integrity check failed: {result}"
                )

        finally:
            connection.close()

        photos_directory = get_photos_directory()

        try:
            with zipfile.ZipFile(
                destination,
                "x",
                compression=zipfile.ZIP_DEFLATED,
            ) as archive:
                archive.write(snapshot_path, "myco.db")

                if photos_directory.exists():
                    for photo_path in photos_directory.rglob("*"):
                        if photo_path.is_file():
                            relative_path = photo_path.relative_to(
                                photos_directory
                            )

                            archive.write(
                                photo_path,
                                Path("photos") / relative_path,
                            )

        except Exception:
            # Never leave an incomplete archive masquerading as a backup.
            destination.unlink(missing_ok=True)
            raise


MAX_BACKUP_FILES = 10000
MAX_BACKUP_BYTES = 8 * 1024**3
MAX_IMAGE_BYTES = 100 * 1024**2
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
REQUIRED_TABLES = {
    "projects", "jars", "boxes", "events", "break_and_shake",
    "spawn_to_bulk", "fruiting_conditions", "harvests", "drying", "photos",
}


def _checked_archive_entries(archive: zipfile.ZipFile) -> dict[str, zipfile.ZipInfo]:
    """Validate ZIP entry names and sizes before extracting anything."""
    entries = archive.infolist()
    if len(entries) > MAX_BACKUP_FILES:
        raise ValueError("Backup contains too many entries.")
    if sum(entry.file_size for entry in entries) > MAX_BACKUP_BYTES:
        raise ValueError("Backup exceeds the 8 GB uncompressed limit.")

    checked = {}
    for entry in entries:
        # Do not normalize away unsafe names. Restore must use these exact paths.
        name = entry.filename
        path = PurePosixPath(name)
        parts = path.parts
        if (not name or "\\" in name or ":" in name or "\x00" in name
                or name.startswith("/") or any(part in (".", "..", "") for part in name.rstrip("/").split("/"))):
            raise ValueError(f"Unsafe archive entry: {name}")
        if name in checked:
            raise ValueError(f"Duplicate archive entry: {name}")
        file_type = (entry.external_attr >> 16) & 0o170000
        if file_type not in (0, 0o100000, 0o040000):
            raise ValueError(f"Unsupported archive entry type: {name}")
        if entry.is_dir():
            if parts[0] != "photos":
                raise ValueError(f"Unexpected archive directory: {name}")
        elif name == "myco.db":
            pass
        elif (len(parts) == 3 and parts[0] == "photos"
              and parts[1].isdecimal() and int(parts[1]) > 0
              and Path(parts[2]).suffix.lower() in IMAGE_EXTENSIONS):
            if entry.file_size > MAX_IMAGE_BYTES:
                raise ValueError(f"Photograph exceeds 100 MB: {name}")
        else:
            raise ValueError(f"Unexpected archive file: {name}")
        checked[name] = entry

    if "myco.db" not in checked or checked["myco.db"].is_dir():
        raise ValueError("Backup does not contain myco.db.")
    return checked


def validate_database(database_path: Path) -> dict:
    """Check a SQLite snapshot for integrity, relationships and schema compatibility."""
    database_path = Path(database_path)
    if not database_path.is_file():
        raise FileNotFoundError(f"Database not found: {database_path}")
    connection = sqlite3.connect(database_path.as_uri() + "?mode=ro", uri=True)
    try:
        if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("Database integrity check failed.")
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        if version != SCHEMA_VERSION:
            raise ValueError(f"Incompatible schema version: {version} (expected {SCHEMA_VERSION}).")
        tables = {row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )}
        missing = REQUIRED_TABLES - tables
        if missing:
            raise ValueError(f"Missing database tables: {', '.join(sorted(missing))}")
        if connection.execute("PRAGMA foreign_key_check").fetchone() is not None:
            raise ValueError("Database contains foreign-key violations.")
        return {
            "projects": connection.execute("SELECT COUNT(*) FROM projects").fetchone()[0],
            "events": connection.execute("SELECT COUNT(*) FROM events").fetchone()[0],
            "photos": connection.execute("SELECT COUNT(*) FROM photos").fetchone()[0],
            "photo_paths": [row[0] for row in connection.execute("SELECT file_path FROM photos")],
            "schema_version": version,
        }
    finally:
        connection.close()


def validate_backup(backup_path: Path) -> dict:
    """Validate a backup archive and its referenced images without changing live data."""
    backup_path = Path(backup_path)
    if not backup_path.is_file() or not zipfile.is_zipfile(backup_path):
        raise ValueError("The selected backup is not a valid ZIP file.")

    with tempfile.TemporaryDirectory() as temporary_directory:
        with zipfile.ZipFile(backup_path, "r") as archive:
            entries = _checked_archive_entries(archive)
            if archive.testzip() is not None:
                raise ValueError("The backup contains a damaged ZIP entry.")
            database_path = Path(temporary_directory) / "myco.db"
            with archive.open("myco.db") as source, database_path.open("wb") as target:
                shutil.copyfileobj(source, target)
            summary = validate_database(database_path)

            # SQLite stores photo paths relative to the managed photos directory.
            for relative_name in summary["photo_paths"]:
                if not isinstance(relative_name, str):
                    raise ValueError("Invalid photograph path in database.")
                name = "photos/" + relative_name.replace("\\", "/")
                if name not in entries or entries[name].is_dir():
                    raise ValueError(f"Missing photograph: {name}")
                # Decode directly from bytes to avoid leaving a temporary
                # image file open on Windows during directory cleanup.
                with archive.open(name) as source:
                    image_bytes = source.read(MAX_IMAGE_BYTES + 1)
                if len(image_bytes) > MAX_IMAGE_BYTES:
                    raise ValueError(f"Photograph exceeds 100 MB: {name}")
                if QImage.fromData(image_bytes).isNull():
                    raise ValueError(f"Unreadable photograph: {name}")

    return {key: summary[key] for key in ("projects", "events", "photos", "schema_version")}


def cleanup_automatic_backups(
    backup_directory: Path,
    keep: int = 3,
) -> None:
    """
    Retain the newest automatic backups.

    Only files using MycoHelper's automatic-backup naming
    convention are eligible for deletion.
    """
    if keep < 1:
        raise ValueError("At least one automatic backup must be retained.")

    backups = sorted(
        backup_directory.glob("MycoHelper_AutoBackup_*.zip"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )

    for old_backup in backups[keep:]:
        old_backup.unlink()


def restore_backup(backup_path: Path) -> Path:
    """
    Restore a validated MycoHelper backup.

    Stage replacement data before changing live files.
    Preserve the previous data directory for recovery.

    Returns the location of the previous data directory.
    """
    backup_path = Path(backup_path)

    # Do not overwrite evidence of an interrupted earlier restore.
    if read_restore_journal() is not None:
        raise RuntimeError(
            "An unfinished restore journal exists. Resolve it before restoring again."
        )
    validate_backup(backup_path)

    live_root = get_database_path().parent.parent
    local_app_data = live_root.parent

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    previous_root = local_app_data / f"MycoHelper-before-restore-{timestamp}"

    # Store the pre-restore backup in the user's configured location.
    # Keep staging and recovery directories on the local filesystem.
    backup_directory = require_backup_directory()

    # The AutoBackup prefix identifies files eligible for retention cleanup.
    # Manually created backups must never be deleted automatically.
    safety_backup = (
        backup_directory / f"MycoHelper_AutoBackup_{timestamp}.zip"
    )

    if previous_root.exists() or safety_backup.exists():
        raise FileExistsError("A restore safety file already exists. Try again.")

    # Create a separate recovery ZIP before replacing anything.
    create_backup(safety_backup)

    staging_root = Path(
        tempfile.mkdtemp(
            prefix="MycoHelper-restore-",
            dir=local_app_data,
        )
    )

    old_moved = False
    new_installed = False
    journal_state = {
        "operation_id": timestamp,
        "live_root": str(live_root),
        "previous_root": str(previous_root),
        "staging_root": str(staging_root),
        "recovery_zip": str(safety_backup),
    }
    journal_started = False

    try:
        with zipfile.ZipFile(backup_path, "r") as archive:
            entries = _checked_archive_entries(archive)
            for name, entry in entries.items():
                path = PurePosixPath(name)
                if entry.is_dir():
                    continue
                if name == "myco.db":
                    destination = staging_root / "data" / "myco.db"
                elif path.parts[0] == "photos" and len(path.parts) >= 3:
                    destination = staging_root.joinpath(*path.parts)
                else:
                    raise ValueError(f"Unexpected backup entry: {name}")

                destination.parent.mkdir(parents=True, exist_ok=True)

                with archive.open(entry) as source:
                    with destination.open("wb") as target:
                        shutil.copyfileobj(source, target)

        staged_database = staging_root / "data" / "myco.db"

        if not staged_database.is_file():
            raise ValueError("The staged database is missing.")

        # Reuse the same database checks as archive validation.
        validate_database(staged_database)

        # Record intent before each consequential directory change.
        write_restore_journal(journal_state, "prepared")
        journal_started = True
        if live_root.exists():
            live_root.rename(previous_root)
            old_moved = True
        # Record that the original directory has been preserved.
        if old_moved:
            write_restore_journal(journal_state, "original_moved")

        try:
            staging_root.rename(live_root)
            new_installed = True
            # The replacement now occupies the live data directory.
            write_restore_journal(journal_state, "replacement_installed")

            # Verification happens before old data is removed.
            verify_restored_database(
                live_root / "data" / "myco.db"
            )
            # The installed database passed verification.
            write_restore_journal(journal_state, "verified")

        except Exception as restore_error:
            # Keep the failed replacement for diagnosis rather than
            # deleting it before the original data is recovered.
            failed_root = local_app_data / (
                f"MycoHelper-failed-restore-{timestamp}"
            )

            try:
                if new_installed and live_root.exists():
                    live_root.rename(failed_root)
                    new_installed = False

                if old_moved and previous_root.exists():
                    previous_root.rename(live_root)
                    old_moved = False

            except Exception as rollback_error:
                raise RuntimeError(
                    "Restoration failed and automatic rollback also failed.\n"
                    f"Restore error: {restore_error}\n"
                    f"Rollback error: {rollback_error}\n"
                    f"Original data location: {previous_root}\n"
                    f"Failed replacement location: {failed_root}\n"
                    f"Recovery ZIP: {safety_backup}\n"
                    "Do not attempt another restore until these files "
                    "have been inspected."
                ) from rollback_error

            # Normal exception rollback completed; preserve the recovery ZIP.
            clear_restore_journal(timestamp)
            journal_started = False
            raise RuntimeError(
                "Restoration failed verification. "
                "The previous data has been restored.\n"
                f"Reason: {restore_error}\n"
                f"Recovery ZIP: {safety_backup}"
            ) from restore_error

        # The replacement passed verification.
        # Cleanup failures should not undo a successful restore.
        try:
            if old_moved and previous_root.exists():
                shutil.rmtree(previous_root)

            cleanup_automatic_backups(
                backup_directory,
                keep=3,
            )

        except OSError as error:
            print(
                f"Restore succeeded, but cleanup was incomplete: {error}"
            )

        write_restore_journal(journal_state, "complete")
        clear_restore_journal(timestamp)
        journal_started = False
        return safety_backup

    finally:
        # If staging was successfully installed, this path no longer exists.
        # Otherwise remove the unused staging directory.
        if not new_installed and staging_root.exists():
            shutil.rmtree(staging_root)
        if journal_started and not old_moved and not new_installed:
            # No original data was moved, so there is nothing to recover.
            clear_restore_journal(timestamp)


def verify_restored_database(database_path: Path) -> None:
    """Check the installed database using the shared validator."""
    validate_database(database_path)
