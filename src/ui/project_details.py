from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QGroupBox,
    QPushButton,
    QTableWidgetItem,
    QTableWidget,
    QDialogButtonBox,
)

from cultivation_repository import get_jars, get_boxes


class ProjectDetailsDialog(QDialog):
    """Display the cultivation units associated with a project."""

    def load_cultivation_units(self) -> None:
        """Load this project's jars and boxes from SQLite"""

        jars = get_jars(self.project_id)
        boxes = get_boxes(self.project_id)

        self.jars_table.setRowCount(len(jars))

        for row, (jar_id, jar_number) in enumerate(jars):
            self.jars_table.setItem(
                row,
                0,
                QTableWidgetItem(str(jar_number))
            )

        self.boxes_table.setRowCount(len(boxes))

        for row, (box_id, box_number, description) in enumerate(boxes):
            self.boxes_table.setItem(
                row,
                0,
                QTableWidgetItem(str(box_number))
            )

            self.boxes_table.setItem(
                row,
                1,
                QTableWidgetItem(description or "")
            )

        self.jars_table.resizeColumnsToContents()
        self.boxes_table.resizeColumnsToContents()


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
        self.jars_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.jars_table.setHorizontalHeaderLabels(["Jar Number"])

        jars_layout.addWidget(self.jars_table)

        layout.addWidget(jars_group)

        boxes_group = QGroupBox("Fruiting Boxes")
        boxes_layout = QVBoxLayout(boxes_group)

        self.boxes_table = QTableWidget(0, 2)
        self.boxes_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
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
        self.load_cultivation_units()