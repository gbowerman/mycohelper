from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QGroupBox,
    QPushButton,
    QTableWidget,
    QDialogButtonBox,
)


class ProjectDetailsDialog(QDialog):
    """Display the cultivation units associated with a project."""

    def __init__(self, project_id: int, project_name: str, parent=None):
        super().__init__(parent)

        self.project_id = project_id

        self.setWindowTitle(f"MycoHelper - {project_name}")
        self.resize(650, 500)

        layout = QVBoxLayout(self)

        heading = QLabel(f"Project: {project_name}")
        layout.addWidget(heading)

        # Jars and boxes are separate because they represent
        # different stages of the cultivation lifecycle.
        jars_group = QGroupBox("Grain Jars")
        jars_layout = QVBoxLayout(jars_group)

        self.jars_table = QTableWidget(0, 1)
        self.jars_table.setHorizontalHeaderLabels(["Jar Number"])

        jars_layout.addWidget(self.jars_table)

        layout.addWidget(jars_group)

        boxes_group = QGroupBox("Fruiting Boxes")
        boxes_layout = QVBoxLayout(boxes_group)

        self.boxes_table = QTableWidget(0, 2)
        self.boxes_table.setHorizontalHeaderLabels(
            ["Box Number", "Description"]
        )

        boxes_layout.addWidget(self.boxes_table)

        layout.addWidget(boxes_group)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Close
        )

        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)