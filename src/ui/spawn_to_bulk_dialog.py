from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QComboBox,
    QDateEdit,
    QTextEdit,
    QDialogButtonBox,
    QMessageBox,
)

from cultivation_repository import get_jars, get_boxes


class SpawnToBulkDialog(QDialog):
    """Collect details of a jar-to-box transfer."""

    def __init__(self, project_id: int, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Record Spawn to Bulk")
        self.resize(450, 320)

        layout = QFormLayout(self)

        self.jar = QComboBox()
        self.box = QComboBox()

        # Display unit numbers while retaining their database IDs.
        for jar_id, jar_number in get_jars(project_id):
            self.jar.addItem(f"Jar {jar_number}", jar_id)

        for box_id, box_number, description in get_boxes(project_id):
            label = f"Box {box_number}"

            if description:
                label += f" - {description}"

            self.box.addItem(label, box_id)

        self.event_date = QDateEdit()
        self.event_date.setCalendarPopup(True)
        self.event_date.setDate(QDate.currentDate())

        self.notes = QTextEdit()
        self.notes.setPlaceholderText(
            "Optional observations about the transfer..."
        )
        self.notes.setMaximumHeight(100)

        layout.addRow("Jar:", self.jar)
        layout.addRow("Box:", self.box)
        layout.addRow("Date:", self.event_date)
        layout.addRow("Notes:", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)

    def validate_and_accept(self) -> None:
        """Require both a source jar and destination box."""
        if self.jar.currentData() is None:
            QMessageBox.warning(
                self,
                "No Jars Available",
                "Add a grain jar to this project first.",
            )
            return

        if self.box.currentData() is None:
            QMessageBox.warning(
                self,
                "No Boxes Available",
                "Add a fruiting box to this project first.",
            )
            return

        self.accept()

    def get_data(self) -> dict:
        """Return values suitable for the event repository."""
        return {
            "jar_id": self.jar.currentData(),
            "box_id": self.box.currentData(),
            "event_date": self.event_date.date().toString("yyyy-MM-dd"),
            "notes": self.notes.toPlainText().strip() or None,
        }