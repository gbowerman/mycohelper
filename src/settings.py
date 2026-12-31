import json
import os

from pathlib import Path


def get_settings_path() -> Path:
    """Return the location of MycoHelper's application settings."""
    local_app_data = os.environ.get("LOCALAPPDATA")

    if not local_app_data:
        raise RuntimeError("LOCALAPPDATA is not defined.")

    return Path(local_app_data) / "MycoHelper" / "settings.json"


def get_default_backup_directory() -> Path:
    """Return the default location for MycoHelper backups."""
    return get_settings_path().parent / "Backups"


def load_settings() -> dict:
    """Load saved preferences, using defaults when none exist."""
    settings_path = get_settings_path()

    defaults = {
        "backup_directory": str(get_default_backup_directory()),
    }

    if not settings_path.exists():
        return defaults

    with settings_path.open("r", encoding="utf-8") as file:
        saved = json.load(file)

    if not isinstance(saved, dict):
        raise ValueError("Invalid MycoHelper settings file.")

    return {**defaults, **saved}


def save_settings(settings: dict) -> None:
    """Save application preferences as formatted JSON."""
    settings_path = get_settings_path()
    settings_path.parent.mkdir(parents=True, exist_ok=True)

    # Write a temporary file first to avoid leaving partially
    # written settings if the application is interrupted.
    temporary_path = settings_path.with_suffix(".tmp")

    try:
        with temporary_path.open("w", encoding="utf-8") as file:
            json.dump(settings, file, indent=4)

        temporary_path.replace(settings_path)

    finally:
        temporary_path.unlink(missing_ok=True)


def get_backup_directory() -> Path:
    """Return the user's configured backup directory."""
    settings = load_settings()

    return Path(settings["backup_directory"]).expanduser()