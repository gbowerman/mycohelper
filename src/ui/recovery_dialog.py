"""Startup dialog for reviewing and recovering interrupted restores."""

from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QDialogButtonBox, QMessageBox
from recovery import (
    inspect_recovery, recover_original_data,
    inspect_completed_restore, accept_completed_restore,
)


class RecoveryDialog(QDialog):
    """Show recovery status and require explicit approval to restore original data."""

    def __init__(self, state: dict, parent=None):
        super().__init__(parent)
        self.state = state
        self.recovered = False
        self.setWindowTitle("MycoHelper Restore Recovery")
        self.resize(650, 320)
        layout = QVBoxLayout(self)
        allowed, reason = inspect_recovery(state)
        message = QLabel(
            f"Interrupted restore: {state['phase']}\n\n"
            f"Original: {state['previous_root']}\n"
            f"Live: {state['live_root']}\n"
            f"Staged: {state['staging_root']}\n"
            f"Recovery ZIP: {state['recovery_zip']}\n\n"
            f"{reason}"
        )
        message.setWordWrap(True)
        layout.addWidget(message)
        self.restore_button = QPushButton("Restore Original Data")
        self.restore_button.setEnabled(allowed)
        self.restore_button.clicked.connect(self.restore_original)
        layout.addWidget(self.restore_button)
        completed_allowed, completed_reason = inspect_completed_restore(state)
        self.keep_button = QPushButton("Keep Completed Restore")
        self.keep_button.setEnabled(completed_allowed)
        self.keep_button.setToolTip(completed_reason)
        self.keep_button.clicked.connect(self.keep_completed)
        layout.addWidget(self.keep_button)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def restore_original(self) -> None:
        """Perform recovery only after a second explicit confirmation."""
        choice = QMessageBox.question(
            self, "Confirm Recovery",
            "Restore the original cultivation data? Any installed replacement "
            "will be retained in a separate directory.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if choice != QMessageBox.StandardButton.Yes:
            return
        try:
            location = recover_original_data(self.state["operation_id"])
        except Exception as error:
            QMessageBox.critical(self, "Recovery Failed", str(error))
            return
        self.recovered = True
        QMessageBox.information(
            self, "Recovery Complete",
            f"Original data restored and verified.\n\nPreserved location: {location}\n\n"
            "Close and restart MycoHelper to load the recovered data.",
        )
        self.accept()

    def keep_completed(self) -> None:
        """Confirm that the user wants to retain the installed database."""
        choice = QMessageBox.question(
            self, "Keep Completed Restore",
            "The installed database validates and the journal says complete.\n\n"
            "Keep the installed data and dismiss the journal? "
            "No database, photographs, or backups will be deleted.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if choice != QMessageBox.StandardButton.Yes:
            return
        try:
            accept_completed_restore(self.state["operation_id"])
        except Exception as error:
            QMessageBox.critical(self, "Unable to Complete Recovery", str(error))
            return
        QMessageBox.information(
            self, "Restore Retained",
            "The journal has been cleared. Restart MycoHelper to load the installed data.",
        )
        self.accept()
