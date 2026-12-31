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
    QComboBox
)
from event_repository import get_event_measurement, get_event_associations
from cultivation_repository import get_jars, get_boxes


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

        self.jar_combo = None
        self.box_combo = None

        associations = get_event_associations(event_data["id"])

        if self.event_type in ("break_and_shake", "spawn_to_bulk"):
            self.jar_combo = QComboBox()

            for jar_id, jar_number in get_jars(event_data["project_id"]):
                self.jar_combo.addItem(f"Jar {jar_number}", jar_id)

            index = self.jar_combo.findData(associations["jar_id"])

            if index >= 0:
                self.jar_combo.setCurrentIndex(index)

            layout.addRow("Jar:", self.jar_combo)

        if self.event_type in (
            "spawn_to_bulk",
            "fruiting_conditions",
            "harvest",
        ):
            self.box_combo = QComboBox()

            for box_id, box_number, description in get_boxes(
                event_data["project_id"]
            ):
                label = f"Box {box_number}"

                if description:
                    label += f" - {description}"

                self.box_combo.addItem(label, box_id)

            index = self.box_combo.findData(associations["box_id"])

            if index >= 0:
                self.box_combo.setCurrentIndex(index)

            layout.addRow("Box:", self.box_combo)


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

        if self.jar_combo is not None:
            data["jar_id"] = self.jar_combo.currentData()

        if self.box_combo is not None:
            data["box_id"] = self.box_combo.currentData()

        return data