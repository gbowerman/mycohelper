import sys

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import QLockFile
from pathlib import Path
from PySide6.QtGui import QIcon

from database import initialize_database
from ui.main_window import MainWindow
from settings import get_settings_path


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