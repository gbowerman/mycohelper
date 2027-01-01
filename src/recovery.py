"""Conservative recovery of an interrupted MycoHelper directory replacement."""

from pathlib import Path
from database import get_database_path
from backup import validate_database
from recovery_photos import verify_recovery_photos
from restore_journal import clear_restore_journal, read_restore_journal


def validate_recovery_data(root: Path) -> None:
    """Require valid SQLite data and decodable referenced photographs."""
    summary = validate_database(root / "data" / "myco.db")
    if not isinstance(summary, dict) or not isinstance(summary.get("photo_paths"), list):
        raise ValueError("Database validation did not return photograph paths.")
    verify_recovery_photos(root, summary["photo_paths"])


def inspect_recovery(state: dict) -> tuple[bool, str]:
    """Report whether the original data can safely be put back in place."""
    live = Path(state["live_root"])
    previous = Path(state["previous_root"])
    operation = state["operation_id"]
    expected_live = get_database_path().parent.parent

    # The journal is not a license to rename arbitrary filesystem paths.
    if (live != expected_live or previous.parent != live.parent
            or previous.name != f"MycoHelper-before-restore-{operation}"):
        return False, "Journal paths do not match MycoHelper's expected locations."
    if not previous.is_dir():
        return False, "Original data directory is unavailable. No automatic action is safe."
    try:
        validate_recovery_data(previous)
    except Exception as error:
        return False, f"Original database failed validation: {error}"

    if live.exists() and not live.is_dir():
        return False, "Live data path is not a directory."
    if live.is_dir():
        try:
            validate_recovery_data(live)
        except Exception as error:
            return False, f"Live data exists but is not validated: {error}. Manual inspection required."
        return True, "Both original and live databases validate. The live replacement will be preserved."
    return True, "Live data directory is missing. The validated original can be restored."


def recover_original_data(operation_id: str) -> Path:
    """Restore validated original data without deleting the live replacement."""
    state = read_restore_journal()
    if state is None or state["operation_id"] != operation_id:
        raise RuntimeError("Restore journal changed. Recovery was cancelled.")
    allowed, reason = inspect_recovery(state)
    if not allowed:
        raise RuntimeError(reason)

    live = Path(state["live_root"])
    previous = Path(state["previous_root"])
    failed = live.parent / f"MycoHelper-interrupted-replacement-{operation_id}"
    if failed.exists():
        raise FileExistsError(f"Recovery destination already exists: {failed}")

    moved_replacement = False
    if live.exists():
        live.rename(failed)
        moved_replacement = True
    try:
        previous.rename(live)
        validate_recovery_data(live)
    except Exception:
        # Preserve both directories if rollback cannot be completed.
        if live.exists() and not previous.exists():
            live.rename(previous)
        if moved_replacement and failed.exists() and not live.exists():
            failed.rename(live)
        raise

    # Keep the recovery ZIP and any interrupted replacement for inspection.
    clear_restore_journal(operation_id)
    return failed if moved_replacement else live


def inspect_completed_restore(state: dict) -> tuple[bool, str]:
    """Allow journal dismissal only for a verified, completed restore."""
    if state.get("phase") != "complete":
        return False, "Restore is not recorded as complete. Manual review is required."

    live = Path(state["live_root"])
    previous = Path(state["previous_root"])
    operation = state["operation_id"]
    expected_live = get_database_path().parent.parent
    if (live != expected_live or previous.parent != live.parent
            or previous.name != f"MycoHelper-before-restore-{operation}"):
        return False, "Journal paths do not match MycoHelper's expected locations."
    if not live.is_dir():
        return False, "Live data directory is missing."
    try:
        validate_recovery_data(live)
    except Exception as error:
        return False, f"Live database failed validation: {error}"
    return True, "The installed database validates. Existing files will be preserved."


def accept_completed_restore(operation_id: str) -> None:
    """Keep the installed database and dismiss only its completed journal."""
    state = read_restore_journal()
    if state is None or state.get("operation_id") != operation_id:
        raise RuntimeError("Restore journal changed. Operation cancelled.")
    allowed, reason = inspect_completed_restore(state)
    if not allowed:
        raise RuntimeError(reason)
    # No directory or ZIP cleanup here: only remove the journal.
    clear_restore_journal(operation_id)
