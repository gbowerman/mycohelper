from pathlib import Path

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QListWidget,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QDialogButtonBox,
)

from photo_repository import (
    add_photo,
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

        layout.addWidget(self.add_photo_button)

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
            self.photo_list.addItem(
                caption or Path(file_path).name
            )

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