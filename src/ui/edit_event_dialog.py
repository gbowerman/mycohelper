from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDialog,
    QDoubleSpinBox,
    QCheckBox,
    QFormLayout,
    QLabel,
    QDateEdit,
    QTextEdit,
    QDialogButtonBox,
)
from event_repository import get_event_measurement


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

        self.event_type = event_data["event_type"]
        self.measurement = None
        self.has_measurement = None

        measurement_labels = {
            "fruiting_conditions": ("Temperature:", " °C"),
            "harvest": ("Fresh weight:", " g"),
            "drying": ("Dry weight:", " g"),
        }

        if self.event_type in measurement_labels:
            label, suffix = measurement_labels[self.event_type]

            self.measurement = QDoubleSpinBox()
            self.measurement.setRange(0, 100000)
            self.measurement.setDecimals(1)
            self.measurement.setSuffix(suffix)

            if self.event_type == "fruiting_conditions":
                self.measurement.setMaximum(30)

            current_value = get_event_measurement(event_data["id"])

            if current_value is not None:
                self.measurement.setValue(current_value)

            # Fruiting temperatures and fresh weights are optional.
            if self.event_type != "drying":
                self.has_measurement = QCheckBox("Record measurement")
                self.has_measurement.setChecked(current_value is not None)

                self.measurement.setEnabled(current_value is not None)

                self.has_measurement.toggled.connect(
                    self.measurement.setEnabled
                )

                layout.addRow(self.has_measurement)

            layout.addRow(label, self.measurement)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)

    def get_data(self) -> dict:
        """Return updated common fields and optional measurement."""

        data = {
            "event_date": self.event_date.date().toString("yyyy-MM-dd"),
            "notes": self.notes.toPlainText().strip() or None,
        }

        if self.measurement is not None:
            if (
                self.has_measurement is not None
                and not self.has_measurement.isChecked()
            ):
                data["measurement"] = None
            else:
                data["measurement"] = self.measurement.value()

        return data