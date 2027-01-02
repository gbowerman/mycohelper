import json
import os

from pathlib import Path


def get_settings_path() -> Path:
    """
    Return the application settings location.

    Settings are stored outside the cultivation data directory
    so restoring a database cannot overwrite user preferences.
    """
    local_app_data = os.environ.get("LOCALAPPDATA")

    if not local_app_data:
        raise RuntimeError("LOCALAPPDATA is not defined.")

    return (
        Path(local_app_data)
        / "MycoHelperConfig"
        / "settings.json"
    )


def get_default_backup_directory() -> Path:
    """Return the default backup directory outside restored data."""

    local_app_data = Path(os.environ["LOCALAPPDATA"])

    return local_app_data / "MycoHelperBackups"


def load_settings() -> dict:
    """Load saved preferences, using defaults when none exist."""
    migrate_settings()
    settings_path = get_settings_path()

    defaults = {
        "backup_directory": str(get_default_backup_directory()),
        "theme": "system",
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


def migrate_settings() -> None:
    """Move existing settings to the new configuration directory."""

    local_app_data = Path(os.environ["LOCALAPPDATA"])

    old_path = local_app_data / "MycoHelper" / "settings.json"
    new_path = get_settings_path()

    if new_path.exists() or not old_path.exists():
        return

    new_path.parent.mkdir(parents=True, exist_ok=True)

    # Copy rather than move so a failed migration preserves the original.
    import shutil
    shutil.copy2(old_path, new_path)