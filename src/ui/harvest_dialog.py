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


class HarvestDialog(QDialog):
    """Collect details of a harvest from a fruiting box."""

    def __init__(self, project_id: int, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Record Harvest")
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

        self.has_weight = QCheckBox("Record fresh weight")
        self.has_weight.setChecked(True)

        self.fresh_weight = QDoubleSpinBox()
        self.fresh_weight.setRange(0, 100000)
        self.fresh_weight.setDecimals(1)
        self.fresh_weight.setSuffix(" g")

        self.has_weight.toggled.connect(
            self.fresh_weight.setEnabled
        )

        self.notes = QTextEdit()
        self.notes.setPlaceholderText(
            "Optional observations about the harvest..."
        )
        self.notes.setMaximumHeight(100)

        layout.addRow("Box:", self.box)
        layout.addRow("Harvest date:", self.event_date)
        layout.addRow(self.has_weight)
        layout.addRow("Fresh weight:", self.fresh_weight)
        layout.addRow("Notes:", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)

    def validate_and_accept(self) -> None:
        """Require a box before recording a harvest."""
        if self.box.currentData() is None:
            QMessageBox.warning(
                self,
                "No Boxes Available",
                "Add a fruiting box to this project first.",
            )
            return

        self.accept()

    def get_data(self) -> dict:
        """Return harvest details for the event repository."""
        return {
            "box_id": self.box.currentData(),
            "event_date": self.event_date.date().toString("yyyy-MM-dd"),
            "fresh_weight": (
                self.fresh_weight.value()
                if self.has_weight.isChecked()
                else None
            ),
            "notes": self.notes.toPlainText().strip() or None,
        }