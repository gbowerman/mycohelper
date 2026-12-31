import sqlite3
import os
import shutil
import tempfile
import zipfile

from datetime import datetime
from pathlib import Path, PurePosixPath

from database import (
    get_database_path, 
    get_connection,
    SCHEMA_VERSION
)
from photo_repository import get_photos_directory
from settings import get_backup_directory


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


def validate_backup(backup_path: Path) -> dict:
    """
    Validate a MycoHelper backup without modifying live data.

    Checks the ZIP structure, database integrity, schema version,
    and the presence of referenced photographs.

    Returns summary information about the backup.
    """
    backup_path = Path(backup_path)

    if not backup_path.is_file():
        raise FileNotFoundError("Backup file not found.")

    if not zipfile.is_zipfile(backup_path):
        raise ValueError("The selected file is not a valid ZIP archive.")

    with tempfile.TemporaryDirectory() as temporary_directory:
        temporary_path = Path(temporary_directory)
        database_path = temporary_path / "myco.db"

        with zipfile.ZipFile(backup_path, "r") as archive:
            members = archive.namelist()

            if len(members) != len(set(members)):
                raise ValueError("Backup contains duplicate file entries.")

            if "myco.db" not in members:
                raise ValueError(
                    "The backup does not contain a MycoHelper database."
                )

            # Reject unexpected paths rather than extracting arbitrary
            # archive contents onto the user's filesystem.
            for member in members:
                path = Path(member.replace("\\", "/"))

                if (
                    path.is_absolute()
                    or ".." in path.parts
                    or (
                        path.parts
                        and path.parts[0] not in ("myco.db", "photos")
                    )
                    or (
                        path.parts
                        and path.parts[0] == "myco.db"
                        and len(path.parts) != 1
                    )
                ):
                    raise ValueError(
                        f"Unexpected backup entry: {member}"
                    )

            if archive.testzip() is not None:
                raise ValueError("The backup contains a damaged file.")

            # Extract only the database for validation.
            with archive.open("myco.db") as source:
                with database_path.open("wb") as destination:
                    import shutil
                    shutil.copyfileobj(source, destination)

            connection = sqlite3.connect(
                f"file:{database_path.as_posix()}?mode=ro",
                uri=True,
            )

            try:
                integrity = connection.execute(
                    "PRAGMA integrity_check"
                ).fetchone()[0]

                if integrity != "ok":
                    raise ValueError(
                        f"Database integrity check failed: {integrity}"
                    )

                version = connection.execute(
                    "PRAGMA user_version"
                ).fetchone()[0]

                if version != SCHEMA_VERSION:
                    raise ValueError(
                        f"Incompatible schema version: {version}. "
                        f"Expected version {SCHEMA_VERSION}."
                    )

                project_count = connection.execute(
                    "SELECT COUNT(*) FROM projects"
                ).fetchone()[0]

                event_count = connection.execute(
                    "SELECT COUNT(*) FROM events"
                ).fetchone()[0]

                photo_paths = connection.execute(
                    "SELECT file_path FROM photos"
                ).fetchall()

                # Verify that every photograph referenced by SQLite
                # is present in the backup.
                archive_files = set(members)

                for (photo_path,) in photo_paths:
                    normalized = photo_path.replace("\\", "/")
                    relative = Path(normalized)

                    if (
                        relative.is_absolute()
                        or ".." in relative.parts
                    ):
                        raise ValueError(
                            f"Invalid photograph path: {photo_path}"
                        )

                    expected = f"photos/{normalized}"

                    if expected not in archive_files:
                        raise ValueError(
                            f"Missing photograph: {expected}"
                        )

            finally:
                connection.close()

    return {
        "projects": project_count,
        "events": event_count,
        "photos": len(photo_paths),
        "schema_version": version,
    }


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

    # Validate before touching existing application data.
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

    try:
        with zipfile.ZipFile(backup_path, "r") as archive:
            entries = archive.infolist()

            # Apply conservative limits to uncompressed archive contents.
            if len(entries) > 10000:
                raise ValueError("Backup contains too many files.")

            if sum(entry.file_size for entry in entries) > 8 * 1024**3:
                raise ValueError("Backup exceeds the 8 GB restore limit.")

            seen = set()

            for entry in entries:
                name = entry.filename.replace("\\", "/")
                path = PurePosixPath(name)

                # Only restore the database and managed photographs.
                if (
                    path.is_absolute()
                    or ".." in path.parts
                    or ":" in name
                    or not path.parts
                    or path.parts[0] not in ("myco.db", "photos")
                ):
                    raise ValueError(f"Unsafe backup entry: {name}")

                if name in seen:
                    raise ValueError(f"Duplicate backup entry: {name}")

                seen.add(name)

                if entry.is_dir():
                    continue

                # Reject symbolic links stored in ZIP archives.
                file_type = (entry.external_attr >> 16) & 0o170000
                if file_type == 0o120000:
                    raise ValueError(f"Symbolic link not allowed: {name}")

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

        # Verify the staged database before switching directories.
        connection = sqlite3.connect(
            staged_database.as_uri() + "?mode=ro",
            uri=True,
        )

        try:
            result = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            version = connection.execute(
                "PRAGMA user_version"
            ).fetchone()[0]

            if result != "ok" or version != SCHEMA_VERSION:
                raise ValueError("Staged database validation failed.")

        finally:
            connection.close()

        # Move the entire old data directory aside.
        # No existing data is deleted during this operation.
        if live_root.exists():
            live_root.rename(previous_root)
            old_moved = True

        try:
            staging_root.rename(live_root)
            new_installed = True

        except Exception:
            # Restore the previous directory if installation fails.
            if old_moved:
                previous_root.rename(live_root)
                old_moved = False
            raise

        # Verify the newly installed database before removing recovery data.
        verify_restored_database(
            live_root / "data" / "myco.db"
        )

        # Cleanup failures must not invalidate an otherwise successful restore.
        try:
            if old_moved and previous_root.exists():
                shutil.rmtree(previous_root)

            cleanup_automatic_backups(
                backup_directory,
                keep=3,
            )

        except OSError as error:
            print(f"Restore succeeded, but cleanup was incomplete: {error}")

        return safety_backup

    finally:
        # If staging was successfully installed, this path no longer exists.
        # Otherwise remove the unused staging directory.
        if not new_installed and staging_root.exists():
            shutil.rmtree(staging_root)


def verify_restored_database(database_path: Path) -> None:
    """
    Verify the restored database is readable and compatible.

    Raises an exception if integrity or schema validation fails.
    """
    connection = sqlite3.connect(
        database_path.as_uri() + "?mode=ro",
        uri=True,
    )

    try:
        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        if integrity != "ok":
            raise RuntimeError(
                f"Restored database integrity check failed: {integrity}"
            )

        version = connection.execute(
            "PRAGMA user_version"
        ).fetchone()[0]

        if version != SCHEMA_VERSION:
            raise RuntimeError(
                f"Incompatible restored schema version: {version}"
            )

        # Confirm the application's essential tables are readable.
        connection.execute(
            "SELECT COUNT(*) FROM projects"
        ).fetchone()

        connection.execute(
            "SELECT COUNT(*) FROM events"
        ).fetchone()

        connection.execute(
            "SELECT COUNT(*) FROM photos"
        ).fetchone()

    finally:
        connection.close()