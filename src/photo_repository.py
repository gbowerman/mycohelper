import shutil
import uuid
from pathlib import Path

from database import get_connection, get_data_directory


def get_photos_directory() -> Path:
    """Return the directory used to store event photographs."""
    photos_dir = get_data_directory().parent / "photos"
    photos_dir.mkdir(parents=True, exist_ok=True)
    return photos_dir


def add_photo(event_id: int, source_path: str) -> int:
    """
    Copy a photograph into MycoHelper's managed storage.

    Returns the new photo database ID.
    """
    source = Path(source_path)

    if not source.is_file():
        raise FileNotFoundError(source_path)

    connection = get_connection()

    try:
        event = connection.execute(
            "SELECT id FROM events WHERE id = ?",
            (event_id,),
        ).fetchone()

        if event is None:
            raise ValueError("The selected event no longer exists.")

        event_dir = get_photos_directory() / str(event_id)
        event_dir.mkdir(parents=True, exist_ok=True)

        # UUID filenames avoid collisions when different source
        # photographs happen to have the same filename.
        destination = event_dir / f"{uuid.uuid4().hex}{source.suffix.lower()}"

        shutil.copy2(source, destination)

        relative_path = destination.relative_to(get_photos_directory())

        cursor = connection.execute(
            """
            INSERT INTO photos (event_id, file_path)
            VALUES (?, ?)
            """,
            (event_id, str(relative_path)),
        )

        connection.commit()

        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_photos(event_id: int) -> list[tuple]:
    """Return the photographs associated with an event."""
    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT id, file_path, caption
            FROM photos
            WHERE event_id = ?
            ORDER BY id
            """,
            (event_id,),
        ).fetchall()

    finally:
        connection.close()


def _managed_photo_path(event_id: int, relative_path: str) -> Path:
    """Resolve only photographs inside the specified event directory."""
    root = get_photos_directory().resolve()
    event_dir = (root / str(event_id)).resolve()
    path = (root / relative_path).resolve()
    if not path.is_relative_to(event_dir) or path == event_dir:
        raise ValueError("Photograph path is outside the event directory.")
    return path


def change_photo(photo_id: int, source_path: str) -> None:
    """Replace a managed photograph while retaining its database identity."""
    source = Path(source_path)
    if not source.is_file():
        raise FileNotFoundError(source)
    connection = get_connection()
    replacement = None
    try:
        row = connection.execute(
            "SELECT event_id, file_path FROM photos WHERE id = ?", (photo_id,)
        ).fetchone()
        if row is None:
            raise ValueError("Photograph not found.")
        event_id, old_relative = row
        old_path = _managed_photo_path(event_id, old_relative)
        replacement = old_path.parent / f"{uuid.uuid4().hex}{source.suffix.lower()}"
        shutil.copy2(source, replacement)
        relative = str(replacement.relative_to(get_photos_directory()))
        connection.execute(
            "UPDATE photos SET file_path = ? WHERE id = ?", (relative, photo_id)
        )
        connection.commit()
    except Exception:
        connection.rollback()
        if replacement is not None:
            replacement.unlink(missing_ok=True)
        raise
    finally:
        connection.close()
    # The replacement is committed; report any leftover original explicitly.
    try:
        old_path.unlink(missing_ok=True)
    except OSError as error:
        raise RuntimeError(
            f"Photograph changed, but the old file could not be removed: {old_path}"
        ) from error


def remove_photo(photo_id: int) -> None:
    """Remove one photo record and its managed file."""
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT event_id, file_path FROM photos WHERE id = ?", (photo_id,)
        ).fetchone()
        if row is None:
            raise ValueError("Photograph not found.")
        event_id, relative = row
        path = _managed_photo_path(event_id, relative)
        # The managed file is retained if the database operation fails.
        connection.execute("DELETE FROM photos WHERE id = ?", (photo_id,))
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
    try:
        path.unlink(missing_ok=True)
    except OSError as error:
        raise RuntimeError(
            f"Photograph record removed, but its file could not be removed: {path}"
        ) from error


def delete_event_photos(event_id: int) -> None:
    """
    Remove the managed photograph directory for a deleted event.

    Call only after the database deletion has committed.
    """
    event_dir = get_photos_directory() / str(event_id)

    if event_dir.exists():
        shutil.rmtree(event_dir)


def get_project_photos(project_id: int, limit: int = 6) -> list[tuple]:
    """
    Retrieve the most recent photographs associated with a project.

    Returns:
        (photo_id, file_path, caption, event_date, event_type)
    """
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                p.id,
                p.file_path,
                p.caption,
                e.event_date,
                e.event_type

            FROM photos p

            JOIN events e
                ON e.id = p.event_id

            WHERE e.project_id = ?

            ORDER BY e.event_date DESC, p.id DESC

            LIMIT ?
            """,
            (project_id, limit),
        )

        return cursor.fetchall()

    finally:
        connection.close()