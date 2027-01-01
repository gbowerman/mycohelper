from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QDateEdit,
    QDoubleSpinBox,
    QDialogButtonBox,
    QMessageBox,
    QCheckBox,
)
from PySide6.QtCore import QDate


class ProjectDialog(QDialog):
    def __init__(self, parent=None, project_data: dict | None = None):
        super().__init__(parent)

        self.setWindowTitle(
            "Edit Cultivation Project"
            if project_data is not None
            else "New Cultivation Project"
        )
        self.resize(450, 400)

        layout = QFormLayout(self)

        self.name = QLineEdit()
        self.species = QLineEdit()
        self.strain = QLineEdit()
        self.grain = QLineEdit()
        self.grain.setText("Whole oats")
        
        self.substrate = QLineEdit()
        self.substrate.setText("Coconut coir")
        self.project_type = QComboBox()
        self.project_type.addItem("Grain Spawn", "grain_spawn")
        self.project_type.addItem("Pre-inoculated", "pre_inoculated")

        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate())

        self.inoculation_date = QDateEdit()
        self.inoculation_date.setCalendarPopup(True)
        self.inoculation_date.setDate(QDate.currentDate())

        self.has_inoculation_date = QCheckBox("Known")
        self.has_inoculation_date.setChecked(False)

        self.temperature = QDoubleSpinBox()
        self.temperature.setRange(0, 30)
        self.temperature.setValue(24)
        self.temperature.setSuffix(" °C")

        layout.addRow("Project name:", self.name)
        layout.addRow("Project type:", self.project_type)
        layout.addRow("Species:", self.species)
        layout.addRow("Strain:", self.strain)
        layout.addRow("Start date:", self.start_date)
        layout.addRow("Inoculation date known:", self.has_inoculation_date)
        layout.addRow("Inoculation date:", self.inoculation_date)
        layout.addRow("Grain:", self.grain)
        layout.addRow("Substrate:", self.substrate)
        layout.addRow("Temperature:", self.temperature)

        self.inoculation_date.setEnabled(False)

        self.has_inoculation_date.toggled.connect(
            self.inoculation_date.setEnabled
        )

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)
        
        if project_data is not None:
            self.populate_fields(project_data)

    def validate_and_accept(self):
        if not self.name.text().strip():
            QMessageBox.warning(
                self,
                "Missing Information",
                "Please enter a project name.",
            )
            return

        if not self.species.text().strip():
            QMessageBox.warning(
                self,
                "Missing Information",
                "Please enter a species.",
            )
            return

        self.accept()

    def get_data(self):
        return {
            "name": self.name.text().strip(),
            "project_type": self.project_type.currentData(),
            "species": self.species.text().strip(),
            "strain": self.strain.text().strip() or None,
            "start_date": self.start_date.date().toString("yyyy-MM-dd"),
            "inoculation_date": (
                self.inoculation_date.date().toString("yyyy-MM-dd")
                if self.has_inoculation_date.isChecked()
                else None
            ),
            "grain": self.grain.text().strip() or None,
            "substrate": self.substrate.text().strip() or None,
            "temperature": self.temperature.value(),
        }


    def populate_fields(self, data: dict) -> None:
        """Populate the form with an existing project's values."""

        self.name.setText(data["name"])
        self.species.setText(data["species"])
        self.strain.setText(data["strain"] or "")
        self.grain.setText(data["grain"] or "")
        self.substrate.setText(data["substrate"] or "")

        index = self.project_type.findData(data["project_type"])

        if index >= 0:
            self.project_type.setCurrentIndex(index)

        self.start_date.setDate(
            QDate.fromString(data["start_date"], "yyyy-MM-dd")
        )

        if data["inoculation_date"]:
            self.has_inoculation_date.setChecked(True)

            self.inoculation_date.setDate(
                QDate.fromString(
                    data["inoculation_date"],
                    "yyyy-MM-dd"
                )
            )
        else:
            self.has_inoculation_date.setChecked(False)

        if data["temperature"] is not None:
            self.temperature.setValue(data["temperature"])