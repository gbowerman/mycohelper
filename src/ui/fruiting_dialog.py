from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QComboBox,
    QDateEdit,
    QDoubleSpinBox,
    QTextEdit,
    QDialogButtonBox,
    QMessageBox,
    QCheckBox,
)

from cultivation_repository import get_boxes


class FruitingDialog(QDialog):
    """Collect initial fruiting conditions for a box."""

    def __init__(self, project_id: int, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Start Fruiting Conditions")
        self.resize(450, 320)

        layout = QFormLayout(self)

        self.box = QComboBox()

        for box_id, box_number, description in get_boxes(project_id):
            label = f"Box {box_number}"

            if description:
                label += f" - {description}"

            self.box.addItem(label, box_id)

        self.event_date = QDateEdit()
        self.event_date.setCalendarPopup(True)
        self.event_date.setDate(QDate.currentDate())

        self.has_temperature = QCheckBox("Record temperature")
        self.has_temperature.setChecked(True)

        self.temperature = QDoubleSpinBox()
        self.temperature.setRange(12, 30)
        self.temperature.setValue(22)
        self.temperature.setSuffix(" °C")

        self.has_temperature.toggled.connect(
            self.temperature.setEnabled
        )

        self.notes = QTextEdit()
        self.notes.setPlaceholderText(
            "Optional observations about fruiting conditions..."
        )
        self.notes.setMaximumHeight(100)

        layout.addRow("Box:", self.box)
        layout.addRow("Date:", self.event_date)
        layout.addRow(self.has_temperature)
        layout.addRow("Temperature:", self.temperature)
        layout.addRow("Notes:", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)

    def validate_and_accept(self) -> None:
        """Require a box before saving the event."""
        if self.box.currentData() is None:
            QMessageBox.warning(
                self,
                "No Boxes Available",
                "Add a fruiting box to this project first.",
            )
            return

        self.accept()

    def get_data(self) -> dict:
        """Return the selected fruiting conditions."""
        return {
            "box_id": self.box.currentData(),
            "event_date": self.event_date.date().toString("yyyy-MM-dd"),
            "temperature": (
                self.temperature.value()
                if self.has_temperature.isChecked()
                else None
            ),
            "notes": self.notes.toPlainText().strip() or None,
        }