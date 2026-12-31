"""Persist restore progress outside the cultivation data directory.

This module records recovery information; it does not decide whether
an interrupted restore is safe to resume or roll back.
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from settings import get_settings_path

PHASES = (
    "prepared",
    "original_moved",
    "replacement_installed",
    "verified",
    "complete",
)


def get_restore_journal_path() -> Path:
    """Keep the journal outside the directory that restore replaces."""
    return get_settings_path().parent / "restore_state.json"


def read_restore_journal() -> dict | None:
    """Read the journal, if present, without changing filesystem state."""
    path = get_restore_journal_path()
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as file:
        state = json.load(file)
    if not isinstance(state, dict) or state.get("phase") not in PHASES:
        raise ValueError("Invalid restore journal. Do not start another restore.")
    required = {"operation_id", "live_root", "previous_root", "staging_root", "recovery_zip"}
    if not required.issubset(state):
        raise ValueError("Incomplete restore journal. Do not start another restore.")
    return state


def write_restore_journal(state: dict, phase: str) -> None:
    """Atomically record the intended restore phase before changing files."""
    if phase not in PHASES:
        raise ValueError(f"Unknown restore phase: {phase}")
    path = get_restore_journal_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    updated = dict(state)
    updated["phase"] = phase
    updated["updated_at"] = datetime.now(timezone.utc).isoformat()
    temporary = path.with_suffix(".tmp")
    try:
        with temporary.open("x", encoding="utf-8") as file:
            json.dump(updated, file, indent=2)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def clear_restore_journal(operation_id: str) -> None:
    """Remove only the journal for the operation that just finished."""
    state = read_restore_journal()
    if state is None:
        return
    if state["operation_id"] != operation_id:
        raise RuntimeError("Restore journal belongs to another operation.")
    get_restore_journal_path().unlink()
