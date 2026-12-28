import sys

from PySide6.QtWidgets import QApplication
from pathlib import Path
from PySide6.QtGui import QIcon

from database import initialize_database
from ui.main_window import MainWindow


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


def main():
    database_path = initialize_database()
    print(f"Database: {database_path}")

    app = QApplication(sys.argv)
    icon_path = get_icon_path()
    app.setWindowIcon(QIcon(str(icon_path)))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()