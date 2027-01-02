from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFileDialog,
    QHeaderView,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QLabel,
    QMessageBox,
    QLineEdit
)

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QDialog

from version import APP_NAME, APP_VERSION

from project_repository import (
    create_project,
    get_projects,
    get_project,
    update_project,
    delete_project,
)

from backup import (
    create_backup,
    validate_backup,
    require_backup_directory,
    restore_backup,
)

from settings import load_settings, save_settings
from ui.icons import set_action_icon
from ui.project_dialog import ProjectDialog
from ui.project_details import ProjectDetailsDialog
from ui.settings_dialog import SettingsDialog


class MainWindow(QMainWindow):
    """Display cultivation projects and coordinate project actions."""

    def __init__(self):
        super().__init__()

        self.setWindowTitle(f"{APP_NAME} {APP_VERSION}")
        self.resize(800, 500)

        self.create_menu()
        self.create_layout()
        self.load_projects()

    def create_menu(self) -> None:
        """Create the application menu and Exit action."""
        file_menu = self.menuBar().addMenu("&File")

        backup_action = QAction("Backup...", self)
        backup_action.triggered.connect(self.backup_data)
        file_menu.addAction(backup_action)
        restore_action = QAction("Restore Backup...", self)

        restore_action.triggered.connect(
            self.restore_data
        )

        file_menu.addAction(restore_action)
        file_menu.addSeparator()

        settings_action = QAction("Settings...", self)

        settings_action.triggered.connect(
            self.open_settings
        )

        file_menu.addAction(settings_action)
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)

        file_menu.addAction(exit_action)

    def create_layout(self) -> None:
        """Build the project table and its action buttons."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        title = QLabel("Cultivation Projects")
        main_layout.addWidget(title)

        # Filter the displayed projects without modifying database records.
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText(
            "Search projects by name, species, or strain..."
        )
        self.search_box.setClearButtonEnabled(True)

        main_layout.addWidget(self.search_box)

        self.search_box.textChanged.connect(
            self.filter_projects
        )

        self.project_table = QTableWidget()
        # Hide row numbers because they are display positions, not project IDs.
        self.project_table.verticalHeader().setVisible(False)
        self.project_table.setColumnCount(4)
        self.project_table.setHorizontalHeaderLabels(
            ["Project", "Species", "Strain", "Started"]
        )

        # Let the project name use extra horizontal space.
        header = self.project_table.horizontalHeader()

        header.setSectionResizeMode(
                QHeaderView.ResizeMode.Interactive
        )

        header.resizeSection(0, 300)
        header.resizeSection(1, 150)
        header.resizeSection(2, 150)
        header.resizeSection(3, 120)

        self.project_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.project_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.project_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.project_table.itemSelectionChanged.connect(
            self.update_delete_button
        )

        self.project_table.setSortingEnabled(True)
        main_layout.addWidget(self.project_table)

        button_layout = QHBoxLayout()

        self.new_button = QPushButton("New Project")
        self.delete_button = QPushButton("Delete Project")
        self.delete_button.setEnabled(False)
        self.edit_button = QPushButton("Edit Project")
        self.edit_button.setEnabled(False)

        set_action_icon(self.new_button, "add")
        set_action_icon(self.edit_button, "edit")
        set_action_icon(self.delete_button, "delete")

        button_layout.addWidget(self.new_button)
        button_layout.addWidget(self.edit_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addStretch()

        main_layout.addLayout(button_layout)

        self.new_button.clicked.connect(self.new_project)
        self.edit_button.clicked.connect(self.edit_project)
        self.delete_button.clicked.connect(self.delete_project)

        self.project_table.cellDoubleClicked.connect(
            self.open_project_details
        )
        

    def load_projects(self) -> None:
        """Refresh the table from SQLite, preserving project IDs as item data."""

        self.project_table.setSortingEnabled(False)
        
        projects = get_projects()

        self.project_table.setRowCount(len(projects))

        for row, project in enumerate(projects):
            project_id, name, species, strain, start_date = project

            values = (
                name,
                species,
                strain or "",
                start_date,
            )

            for column, value in enumerate(values):
                item = QTableWidgetItem(value)

                if column == 0:
                    # Keep the database ID separate from the visible project name.
                    item.setData(
                        Qt.ItemDataRole.UserRole,
                        project_id
                    )

                self.project_table.setItem(row, column, item)

        self.project_table.setSortingEnabled(True)
        self.filter_projects(self.search_box.text())

        # Select the first visible project after refreshing.
        self.project_table.clearSelection()

        for row in range(self.project_table.rowCount()):
            if not self.project_table.isRowHidden(row):
                self.project_table.selectRow(row)
                break

        self.update_delete_button()

    def new_project(self) -> None:
        """Collect project details and refresh the table after saving."""
        dialog = ProjectDialog(self)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()

            create_project(**data)

            self.load_projects()
    
    
    def open_project_details(self, row: int, column: int) -> None:
        """Open the details window for the selected project."""

        project_item = self.project_table.item(row, 0)

        if project_item is None:
            return

        # Retrieve the database ID stored in the table item's user data
        project_id = project_item.data(Qt.ItemDataRole.UserRole)
        project_name = project_item.text()

        dialog = ProjectDetailsDialog(
            project_id,
            project_name,
            self
        )

        dialog.exec()


    def delete_project(self) -> None:
        """
        Delete the selected project after explicit confirmation.

        The project ID is retrieved from the table item's user data,
        rather than relying on its position in the displayed table.
        """
        selected_row = self.project_table.currentRow()

        if selected_row < 0:
            return

        project_item = self.project_table.item(selected_row, 0)

        if project_item is None:
            return

        project_id = project_item.data(Qt.ItemDataRole.UserRole)
        project_name = project_item.text()

        confirmation = QMessageBox.question(
            self,
            "Delete Project",
            (
                f'Permanently delete "{project_name}"?\n\n'
                "All associated cultivation records will also be deleted.\n"
                "This action cannot be undone."
            ),
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            deleted = delete_project(project_id)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Deletion Failed",
                f"Could not delete the project:\n{error}",
            )
            return

        if not deleted:
            QMessageBox.warning(
                self,
                "Project Not Found",
                "The selected project no longer exists.",
            )

        self.load_projects()

    
    def update_delete_button(self) -> None:
        """Enable project actions only for a visible selected project."""
        row = self.project_table.currentRow()

        has_selection = (
            row >= 0
            and not self.project_table.isRowHidden(row)
            and bool(self.project_table.selectedItems())
        )

        self.delete_button.setEnabled(has_selection)
        self.edit_button.setEnabled(has_selection)


    def filter_projects(self, text: str) -> None:
        """
        Filter visible projects by name, species, or strain.

        Matching is case-insensitive and does not change SQLite data.
        """
        search_text = text.strip().casefold()

        for row in range(self.project_table.rowCount()):
            searchable_values = []

            # Search only the three descriptive columns.
            for column in (0, 1, 2):
                item = self.project_table.item(row, column)

                if item is not None:
                    searchable_values.append(item.text().casefold())

            matches = any(
                search_text in value
                for value in searchable_values
            )

            self.project_table.setRowHidden(row, not matches)
        
        self.update_delete_button()


    def edit_project(self) -> None:
        """Edit the selected project without changing its database ID."""

        row = self.project_table.currentRow()

        if row < 0:
            return

        item = self.project_table.item(row, 0)

        if item is None:
            return

        project_id = item.data(Qt.ItemDataRole.UserRole)

        project_data = get_project(project_id)

        if project_data is None:
            QMessageBox.warning(
                self,
                "Project Not Found",
                "The selected project no longer exists.",
            )
            self.load_projects()
            return

        dialog = ProjectDialog(self, project_data=project_data)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:
            updated = update_project(
                project_id=project_id,
                **data,
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to Update Project",
                f"Could not update the project:\n{error}",
            )
            return

        if not updated:
            QMessageBox.warning(
                self,
                "Project Not Found",
                "The project no longer exists.",
            )

        self.load_projects()


    def backup_data(self) -> None:
        """Let the user choose a destination for a complete backup."""

        try:
            backup_directory = require_backup_directory()

        except FileNotFoundError:
            QMessageBox.information(
                self,
                "Choose Backup Location",
                (
                    "Your configured backup directory is unavailable.\n\n"
                    "Please choose a new backup location."
                ),
            )

            directory = QFileDialog.getExistingDirectory(
                self,
                "Choose MycoHelper Backup Directory",
                str(Path.home()),
            )

            if not directory:
                return

            backup_directory = Path(directory)

            # Remember the selected location for future backups.
            settings = load_settings()
            settings["backup_directory"] = str(backup_directory)
            save_settings(settings)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Backup Location Error",
                str(error),
            )
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        suggested_name = (
            backup_directory / f"MycoHelper_Backup_{timestamp}.zip"
        )

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Backup MycoHelper",
            str(suggested_name),
            "ZIP Archives (*.zip)",
        )

        if not filename:
            return

        destination = Path(filename)

        if destination.suffix.lower() != ".zip":
            destination = destination.with_suffix(".zip")

        try:
            create_backup(destination)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Backup Failed",
                f"Could not create backup:\n{error}",
            )
            return

        QMessageBox.information(
            self,
            "Backup Complete",
            f"MycoHelper backup saved to:\n{destination}",
        )


    def restore_data(self) -> None:
        """
        Validate and restore a backup after explicit confirmation.

        Close the application after a successful restore so that
        all views are rebuilt from the restored database.
        """
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Select MycoHelper Backup",
            "",
            "ZIP Archives (*.zip)",
        )

        if not filename:
            return

        backup_path = Path(filename)

        try:
            summary = validate_backup(backup_path)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Invalid Backup",
                f"Could not validate the backup:\n{error}",
            )
            return

        confirmation = QMessageBox.warning(
            self,
            "Confirm Restore",
            (
                "Restore this MycoHelper backup?\n\n"
                f"Projects: {summary['projects']}\n"
                f"Events: {summary['events']}\n"
                f"Photographs: {summary['photos']}\n\n"
                "Your current data will be replaced.\n"
                "A safety backup will be created first.\n\n"
                "Close any other running MycoHelper instances before continuing."
            ),
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            recovery_backup = restore_backup(backup_path)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Restore Failed",
                (
                    f"Could not restore the backup:\n{error}\n\n"
                    "Check the MycoHelper data and safety-backup "
                    "directories before attempting another restore."
                ),
            )
            return

        QMessageBox.information(
            self,
            "Restore Complete",
            (
                "The backup has been restored successfully.\n\n"
                f"Recovery backup:\n{recovery_backup}\n\n"
                "MycoHelper will now close.\n"
                "Restart it to load the restored data."
            ),
        )

        self.close()


    def open_settings(self) -> None:
        """Open the application preferences dialog."""
        dialog = SettingsDialog(self)
        dialog.exec()