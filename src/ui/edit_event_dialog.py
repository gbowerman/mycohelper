from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QLabel,
    QDateEdit,
    QTextEdit,
    QDialogButtonBox,
)


class EditEventDialog(QDialog):
    """Edit the common fields of an existing cultivation event."""

    def __init__(self, event_data: dict, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Edit Cultivation Event")
        self.resize(450, 300)

        layout = QFormLayout(self)

        event_type = event_data["event_type"].replace("_", " ").title()

        layout.addRow("Event type:", QLabel(event_type))

        self.event_date = QDateEdit()
        self.event_date.setCalendarPopup(True)

        self.event_date.setDate(
            QDate.fromString(
                event_data["event_date"],
                "yyyy-MM-dd",
            )
        )

        self.notes = QTextEdit()
        self.notes.setPlainText(event_data["notes"] or "")
        self.notes.setMaximumHeight(150)

        layout.addRow("Date:", self.event_date)
        layout.addRow("Notes:", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)

    def get_data(self) -> dict:
        """Return updated values for the event repository."""
        return {
            "event_date": self.event_date.date().toString("yyyy-MM-dd"),
            "notes": self.notes.toPlainText().strip() or None,
        }