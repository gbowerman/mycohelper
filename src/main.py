import sys

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import QLockFile
from pathlib import Path
from PySide6.QtGui import QIcon

from database import initialize_database
from ui.main_window import MainWindow
from settings import get_settings_path
from restore_journal import get_restore_journal_path, read_restore_journal


def get_icon_path() -> Path:
    """
    Locate the application icon in development and packaged builds.

    PyInstaller places bundled resources relative to the application's
    bundle directory, rather than the original src directory.
    """
    if getattr(sys, "frozen", False):
        # Running as a PyInstaller executable.
        base_path = Path(__file__).resolve().parent
    else:
        # Running directly from src/main.py.
        base_path = Path(__file__).resolve().parent.parent

    return base_path / "assets" / "mycohelper.ico"


def main() -> None:
    """Start MycoHelper, allowing only one running instance."""

    app = QApplication(sys.argv)

    # Store the lock outside the database directory so restoring
    # cultivation data cannot remove the lock file.
    lock_directory = get_settings_path().parent
    lock_directory.mkdir(parents=True, exist_ok=True)

    lock_path = lock_directory / "mycohelper.lock"

    lock = QLockFile(str(lock_path))

    # This lock is held for the entire application lifetime.
    # Disable age-based expiry; Qt can still detect stale processes.
    lock.setStaleLockTime(0)

    if not lock.tryLock(0):
        QMessageBox.warning(
            None,
            "MycoHelper Already Running",
            (
                "Another instance of MycoHelper is already running.\n\n"
                "Please close it before launching another instance."
            ),
        )
        return

    try:
        # A crashed restore can temporarily leave the live database absent.
        # Never initialize SQLite until an unfinished restore is resolved.
        try:
            restore_state = read_restore_journal()
        except (OSError, ValueError, TypeError) as error:
            QMessageBox.critical(
                None,
                "Restore Recovery Required",
                (
                    "MycoHelper could not read its restore journal.\n\n"
                    f"Journal: {get_restore_journal_path()}\n"
                    f"Error: {error}\n\n"
                    "No data has been changed. MycoHelper will not start "
                    "until the restore state has been inspected."
                ),
            )
            return

        if restore_state is not None:
            QMessageBox.warning(
                None,
                "Interrupted Restore Detected",
                (
                    "MycoHelper found an unfinished restore operation.\n\n"
                    f"Phase: {restore_state['phase']}\n"
                    f"Original data: {restore_state['previous_root']}\n"
                    f"Live data: {restore_state['live_root']}\n"
                    f"Staged data: {restore_state['staging_root']}\n"
                    f"Recovery ZIP: {restore_state['recovery_zip']}\n\n"
                    "No files have been changed. Startup is blocked to "
                    "protect your cultivation records. Recovery actions "
                    "will be implemented in Milestone 8.5c.3c."
                ),
            )
            return

        database_path = initialize_database()
        print(f"Database: {database_path}")

        app.setWindowIcon(QIcon(str(get_icon_path())))

        window = MainWindow()
        window.show()

        app.exec()

    finally:
        # Release the lock when MycoHelper exits normally.
        lock.unlock()


if __name__ == "__main__":
    main()