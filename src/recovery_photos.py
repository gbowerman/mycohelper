"""Read-only verification of photographs referenced by a recovered database."""

from pathlib import Path, PurePosixPath
from PySide6.QtGui import QImage

MAX_IMAGE_BYTES = 100 * 1024 * 1024
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}


def verify_recovery_photos(data_root: Path, photo_paths: list[str]) -> int:
    """Verify managed photo paths and decode referenced images without modifying files.

    The database validator supplies photo_paths from the photos table.
    Raises ValueError for unsafe, missing, oversized, or unreadable images.
    """
    photos_root = Path(data_root) / 'photos'
    verified = 0
    for raw in photo_paths:
        if not isinstance(raw, str) or not raw or '\\' in raw:
            raise ValueError(f'Invalid photograph path: {raw!r}')
        path = PurePosixPath(raw)
        if (path.is_absolute() or len(path.parts) != 2
                or not path.parts[0].isdecimal() or int(path.parts[0]) < 1
                or path.parts[1] in ('.', '..')
                or Path(path.parts[1]).suffix.lower() not in IMAGE_EXTENSIONS):
            raise ValueError(f'Unsafe photograph path: {raw!r}')
        candidate = photos_root.joinpath(*path.parts)
        if candidate.is_symlink() or candidate.parent.is_symlink():
            raise ValueError(f'Symbolic link not allowed: {raw}')
        if not candidate.is_file():
            raise ValueError(f'Missing photograph: {raw}')
        if candidate.stat().st_size > MAX_IMAGE_BYTES:
            raise ValueError(f'Photograph exceeds 100 MB: {raw}')
        if QImage.fromData(candidate.read_bytes()).isNull():
            raise ValueError(f'Unreadable photograph: {raw}')
        verified += 1
    return verified
