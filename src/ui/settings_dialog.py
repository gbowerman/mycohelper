from pathlib import Path

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QFileDialog,
    QDialogButtonBox,
    QMessageBox,
)

from settings import (
    get_backup_directory,
    load_settings,
    save_settings,
)


class SettingsDialog(QDialog):
    """Allow the user to configure MycoHelper preferences."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("MycoHelper Settings")
        self.resize(600, 180)

        layout = QVBoxLayout(self)

        form = QFormLayout()

        backup_layout = QHBoxLayout()

        self.backup_directory = QLineEdit(
            str(get_backup_directory())
        )

        self.browse_button = QPushButton("Browse...")

        backup_layout.addWidget(self.backup_directory)
        backup_layout.addWidget(self.browse_button)

        form.addRow("Backup location:", backup_layout)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        layout.addWidget(buttons)

        self.browse_button.clicked.connect(
            self.browse_backup_directory
        )

        buttons.accepted.connect(self.save_preferences)
        buttons.rejected.connect(self.reject)

    def browse_backup_directory(self) -> None:
        """Let the user select a backup directory."""
        directory = QFileDialog.getExistingDirectory(
            self,
            "Choose Backup Directory",
            self.backup_directory.text(),
        )

        if directory:
            self.backup_directory.setText(directory)

    def save_preferences(self) -> None:
        """Validate and persist the selected backup directory."""
        directory_text = self.backup_directory.text().strip()

        if not directory_text:
            QMessageBox.warning(
                self,
                "Invalid Directory",
                "Please choose a backup directory.",
            )
            return

        directory = Path(directory_text).expanduser()

        if not directory.is_dir():
            QMessageBox.warning(
                self,
                "Directory Not Found",
                "The selected directory does not exist.",
            )
            return

        try:
            settings = load_settings()
            settings["backup_directory"] = str(directory)
            save_settings(settings)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unable to Save Settings",
                f"Could not save preferences:\n{error}",
            )
            return

        self.accept()
