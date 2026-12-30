from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QAbstractItemView,
    QDateEdit,
    QDoubleSpinBox,
    QTextEdit,
    QDialogButtonBox,
    QMessageBox,
)

from event_repository import get_undried_harvests


class DryingDialog(QDialog):
    """Collect drying details and select contributing harvests."""

    def __init__(self, project_id: int, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Record Drying Session")
        self.resize(500, 450)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Select harvests included in this drying session:"))

        self.harvest_list = QListWidget()

        self.harvest_list.setSelectionMode(
            QAbstractItemView.SelectionMode.MultiSelection
        )

        # Display harvest details but retain the event ID as user data.
        for event_id, date, box_number, fresh_weight in get_undried_harvests(
            project_id
        ):
            weight_text = (
                f"{fresh_weight:.1f} g"
                if fresh_weight is not None
                else "Weight not recorded"
            )

            item = QListWidgetItem(
                f"{date} | Box {box_number} | {weight_text}"
            )

            item.setData(Qt.ItemDataRole.UserRole, event_id)

            self.harvest_list.addItem(item)

        layout.addWidget(self.harvest_list)

        form = QFormLayout()

        self.event_date = QDateEdit()
        self.event_date.setCalendarPopup(True)
        self.event_date.setDate(QDate.currentDate())

        self.dry_weight = QDoubleSpinBox()
        self.dry_weight.setRange(0, 100000)
        self.dry_weight.setDecimals(1)
        self.dry_weight.setSuffix(" g")

        self.notes = QTextEdit()
        self.notes.setPlaceholderText(
            "Optional drying observations..."
        )
        self.notes.setMaximumHeight(100)

        form.addRow("Drying date:", self.event_date)
        form.addRow("Dry weight:", self.dry_weight)
        form.addRow("Notes:", self.notes)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def validate_and_accept(self) -> None:
        """Require at least one selected harvest."""
        if not self.harvest_list.selectedItems():
            QMessageBox.warning(
                self,
                "No Harvests Selected",
                "Select at least one harvest to include in the drying session.",
            )
            return

        self.accept()

    def get_data(self) -> dict:
        """Return the drying details and selected harvest IDs."""
        harvest_ids = [
            item.data(Qt.ItemDataRole.UserRole)
            for item in self.harvest_list.selectedItems()
        ]

        return {
            "harvest_ids": harvest_ids,
            "event_date": self.event_date.date().toString("yyyy-MM-dd"),
            "dry_weight": self.dry_weight.value(),
            "notes": self.notes.toPlainText().strip() or None,
        }