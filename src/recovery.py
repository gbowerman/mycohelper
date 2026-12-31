"""Conservative recovery of an interrupted MycoHelper directory replacement."""

from pathlib import Path
from database import get_database_path
from backup import validate_database
from restore_journal import clear_restore_journal, read_restore_journal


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
        validate_database(previous / "data" / "myco.db")
    except Exception as error:
        return False, f"Original database failed validation: {error}"

    if live.exists() and not live.is_dir():
        return False, "Live data path is not a directory."
    if live.is_dir():
        try:
            validate_database(live / "data" / "myco.db")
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
        validate_database(live / "data" / "myco.db")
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
