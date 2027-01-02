from pathlib import Path
from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QListWidgetItem,
    QLabel,
    QListWidget,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QDialogButtonBox,
)

from photo_repository import (
    add_photo,
    change_photo,
    remove_photo,
    get_photos,
    get_photos_directory,
)


class EventDetailsDialog(QDialog):
    """Display photographs associated with a cultivation event."""

    def __init__(self, event_id: int, parent=None):
        super().__init__(parent)

        self.event_id = event_id

        self.setWindowTitle("Event Photographs")
        self.resize(500, 400)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Attached photographs:"))

        self.photo_list = QListWidget()
        layout.addWidget(self.photo_list)

        self.add_photo_button = QPushButton("Add Photo")
        self.add_photo_button.clicked.connect(self.add_event_photo)

        actions = QHBoxLayout()
        actions.addWidget(self.add_photo_button)
        self.change_photo_button = QPushButton("Change Photo")
        self.remove_photo_button = QPushButton("Remove Photo")
        self.change_photo_button.clicked.connect(self.change_event_photo)
        self.remove_photo_button.clicked.connect(self.remove_event_photo)
        actions.addWidget(self.change_photo_button)
        actions.addWidget(self.remove_photo_button)
        layout.addLayout(actions)
        self.photo_list.itemSelectionChanged.connect(self.update_photo_buttons)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Close
        )
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        self.load_photos()

    def load_photos(self) -> None:
        """Refresh the list of photographs for this event."""
        self.photo_list.clear()

        for photo_id, file_path, caption in get_photos(self.event_id):
            item = QListWidgetItem(caption or Path(file_path).name)
            item.setData(Qt.ItemDataRole.UserRole, photo_id)
            self.photo_list.addItem(item)
        self.update_photo_buttons()

    def add_event_photo(self) -> None:
        """Let the user select and attach a photograph."""
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Select Photograph",
            "",
            "Images (*.jpg *.jpeg *.png *.webp)",
        )

        if not filename:
            return

        try:
            add_photo(self.event_id, filename)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to Add Photo",
                f"Could not attach the photograph:\n{error}",
            )
            return

        self.load_photos()
    def update_photo_buttons(self) -> None:
        selected = self.photo_list.currentItem() is not None
        self.change_photo_button.setEnabled(selected)
        self.remove_photo_button.setEnabled(selected)

    def selected_photo_id(self) -> int | None:
        item = self.photo_list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def change_event_photo(self) -> None:
        photo_id = self.selected_photo_id()
        if photo_id is None:
            return
        filename, _ = QFileDialog.getOpenFileName(
            self, "Replacement Photograph", "", "Images (*.jpg *.jpeg *.png *.webp)"
        )
        if not filename:
            return
        try:
            change_photo(photo_id, filename)
        except Exception as error:
            QMessageBox.critical(self, "Unable to Change Photo", str(error))
            return
        self.load_photos()

    def remove_event_photo(self) -> None:
        photo_id = self.selected_photo_id()
        if photo_id is None:
            return
        confirmation = QMessageBox.question(
            self, "Remove Photo", "Remove the selected photograph from this event?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if confirmation != QMessageBox.StandardButton.Yes:
            return
        try:
            remove_photo(photo_id)
        except Exception as error:
            QMessageBox.critical(self, "Unable to Remove Photo", str(error))
            return
        self.load_photos()
