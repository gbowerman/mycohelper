import sqlite3
from database import initialize_database

# nothing else

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QPushButton,
    QLabel,
    QVBoxLayout
)

database_path = initialize_database()
print(f"Database: {database_path}")

app = QApplication([])

window = QWidget()
window.setWindowTitle("Myco Helper")

layout = QVBoxLayout()

layout.addWidget(QLabel("Hello World"))

exit_button = QPushButton("Exit")
exit_button.clicked.connect(app.quit)

layout.addWidget(exit_button)

window.setLayout(layout)

window.show()

app.exec()

