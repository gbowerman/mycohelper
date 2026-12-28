import sys

from PySide6.QtWidgets import QApplication

from database import initialize_database
from ui.main_window import MainWindow


def main():
    database_path = initialize_database()
    print(f"Database: {database_path}")

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()