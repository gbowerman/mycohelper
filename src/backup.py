import sqlite3
import tempfile
import zipfile

from datetime import datetime
from pathlib import Path

from database import (
    get_database_path, 
    get_connection,
    SCHEMA_VERSION
)
from photo_repository import get_photos_directory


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