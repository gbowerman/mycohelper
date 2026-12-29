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

from cultivation_repository import get_jars


class BreakAndShakeDialog(QDialog):
    """Collect the details of a break-and-shake event."""

    def __init__(self, project_id: int, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Record Break and Shake")
        self.resize(450, 300)

        layout = QFormLayout(self)

        self.jar = QComboBox()

        # Store the database ID separately from the visible jar number.
        for jar_id, jar_number in get_jars(project_id):
            self.jar.addItem(f"Jar {jar_number}", jar_id)

        self.event_date = QDateEdit()
        self.event_date.setCalendarPopup(True)
        self.event_date.setDate(QDate.currentDate())

        self.notes = QTextEdit()
        self.notes.setPlaceholderText(
            "Optional observations, contamination concerns, lessons learned..."
        )
        self.notes.setMaximumHeight(100)

        layout.addRow("Jar:", self.jar)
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
        """Ensure a jar is selected before accepting the dialog."""
        if self.jar.currentData() is None:
            QMessageBox.warning(
                self,
                "No Jars Available",
                "Add a grain jar to this project first.",
            )
            return

        self.accept()

    def get_data(self) -> dict:
        """Return values suitable for the event repository."""
        return {
            "jar_id": self.jar.currentData(),
            "event_date": self.event_date.date().toString("yyyy-MM-dd"),
            "notes": self.notes.toPlainText().strip() or None,
        }