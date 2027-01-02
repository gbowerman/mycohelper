"""Consistent action icons using Qt's platform-provided style."""

from PySide6.QtCore import QSize
from PySide6.QtWidgets import QStyle


ACTION_ICONS = {
    "add": QStyle.StandardPixmap.SP_FileDialogNewFolder,
    "edit": QStyle.StandardPixmap.SP_FileDialogDetailedView,
    "delete": QStyle.StandardPixmap.SP_TrashIcon,
    "close": QStyle.StandardPixmap.SP_DialogCloseButton,
}


def set_action_icon(button, action: str) -> None:
    """Add an icon without replacing a button's text or behavior."""
    if action not in ACTION_ICONS:
        raise ValueError(f"Unknown action icon: {action}")
    button.setIcon(button.style().standardIcon(ACTION_ICONS[action]))
    button.setIconSize(QSize(16, 16))
