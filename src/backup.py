import sqlite3
import tempfile
import zipfile

from datetime import datetime
from pathlib import Path

from database import get_database_path, get_connection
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