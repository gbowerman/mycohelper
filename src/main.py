import sqlite3

conn = sqlite3.connect("myco.db")

# nothing else

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QPushButton,
    QLabel,
    QVBoxLayout
)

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

conn.close()