from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QLabel,
    QMessageBox,
)
from PySide6.QtGui import QAction


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("MycoHelper")
        self.resize(800, 500)

        self.create_menu()
        self.create_layout()
        self.load_example_projects()

    def create_menu(self):
        file_menu = self.menuBar().addMenu("&File")

        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)

        file_menu.addAction(exit_action)

    def create_layout(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        title = QLabel("Cultivation Projects")
        main_layout.addWidget(title)

        self.project_table = QTableWidget()
        self.project_table.setColumnCount(4)
        self.project_table.setHorizontalHeaderLabels(
            ["Project", "Species", "Strain", "Started"]
        )

        self.project_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.project_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        main_layout.addWidget(self.project_table)

        button_layout = QHBoxLayout()

        self.new_button = QPushButton("New Project")
        self.delete_button = QPushButton("Delete Project")

        button_layout.addWidget(self.new_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addStretch()

        main_layout.addLayout(button_layout)

        self.new_button.clicked.connect(self.new_project)
        self.delete_button.clicked.connect(self.delete_project)

    def load_example_projects(self):
        projects = [
            ("Reishi Grow #1", "Ganoderma lucidum", "Red Reishi", "2026-12-15"),
            ("Shiitake Log", "Lentinula edodes", "", "2026-12-20"),
        ]

        self.project_table.setRowCount(len(projects))

        for row, project in enumerate(projects):
            for column, value in enumerate(project):
                self.project_table.setItem(
                    row,
                    column,
                    QTableWidgetItem(value)
                )

        self.project_table.resizeColumnsToContents()

    def new_project(self):
        QMessageBox.information(
            self,
            "New Project",
            "Project creation will be implemented in Milestone 4.2."
        )

    def delete_project(self):
        QMessageBox.information(
            self,
            "Delete Project",
            "Project deletion will be implemented in Milestone 4.3."
        )