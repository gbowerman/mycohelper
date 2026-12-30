from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QScrollArea,
    QDialogButtonBox,
)


class PhotoViewerDialog(QDialog):
    """Display a photograph scaled to fit a resizable dialog."""

    def __init__(
        self,
        image_path: Path,
        caption: str | None = None,
        parent=None,
    ):
        super().__init__(parent)

        self.setWindowTitle("MycoHelper - Photograph")
        self.resize(900, 700)

        # Retain the original pixmap so repeated resizing doesn't
        # progressively reduce image quality.
        self.original_pixmap = QPixmap(str(image_path))

        layout = QVBoxLayout(self)

        self.caption_label = QLabel(caption or image_path.name)
        self.caption_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        layout.addWidget(self.caption_label)

        self.image_label = QLabel()
        self.image_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setWidget(self.image_label)

        layout.addWidget(self.scroll_area)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Close
        )
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        self.update_image()

    def update_image(self) -> None:
        """Scale the original photograph to fit the available space."""

        if self.original_pixmap.isNull():
            self.image_label.setText("Unable to load photograph.")
            return

        available_size = self.scroll_area.viewport().size()

        scaled = self.original_pixmap.scaled(
            available_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        self.image_label.setPixmap(scaled)

    def resizeEvent(self, event) -> None:
        """Rescale the image whenever the viewer is resized."""
        super().resizeEvent(event)
        self.update_image()