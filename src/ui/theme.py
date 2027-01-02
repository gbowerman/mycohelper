"""Shared pale storm-blue palette for MycoHelper's Qt widgets."""

LIGHT_STYLESHEET = """
QWidget {
    background-color: #F1F5F8;
    color: #273747;
    font-size: 10pt;
    font-family: "Segoe UI", "Arial", sans-serif;
}
QDialog, QMainWindow {
    background-color: #F1F5F8;
}
QGroupBox {
    border: 1px solid #CAD6E0;
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 10px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}
QTabWidget::pane {
    border: 1px solid #CAD6E0;
    background-color: #FFFFFF;
}
QTabBar::tab {
    background: #DFE9F1;
    border: 1px solid #CAD6E0;
    padding: 7px 14px;
}
QTabBar::tab:selected {
    background: #FFFFFF;
    border-bottom-color: #FFFFFF;
    color: #426987;
}
QTableWidget, QListWidget, QLineEdit, QTextEdit, QPlainTextEdit,
QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {
    background-color: #FFFFFF;
    color: #273747;
    border: 1px solid #CAD6E0;
    border-radius: 3px;
    selection-background-color: #6C8FA9;
    selection-color: #FFFFFF;
}
QTableWidget, QListWidget {
    alternate-background-color: #F1F6FA;
    gridline-color: #E1EAF1;
    outline: none;
}
QTableWidget::item, QListWidget::item {
    padding: 4px 6px;
}
QTableWidget::item:selected, QListWidget::item:selected {
    background-color: #6C8FA9;
    color: #FFFFFF;
}
QTableWidget::item:focus, QListWidget::item:focus {
    border: 1px solid #426987;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus,
QComboBox:focus, QDateEdit:focus, QSpinBox:focus,
QDoubleSpinBox:focus {
    border: 1px solid #426987;
}
QLabel { background-color: transparent; }
QHeaderView::section {
    background-color: #DFE9F1;
    color: #273747;
    border: 0;
    border-right: 1px solid #CAD6E0;
    border-bottom: 1px solid #CAD6E0;
    padding: 7px 6px;
    font-weight: 600;
}
QPushButton {
    color: #273747;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #FFFFFF, stop:0.45 #EAF2F8,
                                stop:1 #D4E2ED);
    border: 1px solid #9DB5C8;
    border-bottom: 2px solid #819FB6;
    border-radius: 6px;
    padding: 6px 12px;
    min-height: 20px;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #FFFFFF, stop:1 #C8DEED);
    border-color: #6489A6;
}
QPushButton:pressed {
    background: #B7D0E1;
    border: 1px solid #6489A6;
    padding-top: 7px;
    padding-bottom: 5px;
}
QPushButton:focus { border-color: #426987; }
QPushButton:disabled {
    color: #82919D;
    background: #E9EEF2;
    border: 1px solid #CAD6E0;
}
QPushButton[destructive="true"] {
    color: #743B43;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #FFFFFF, stop:1 #F0DDE0);
    border: 1px solid #CBA5AC;
    border-bottom: 2px solid #B98D97;
}
QPushButton[destructive="true"]:hover { background: #F3D1D7; }
QPushButton[destructive="true"]:pressed { background: #E5B9C2; }
QPushButton[destructive="true"]:disabled {
    color: #A6A0A2;
    background: #E9EEF2;
    border: 1px solid #CAD6E0;
}
QMenuBar, QMenu { background-color: #F1F5F8; color: #273747; }
QMenu::item:selected { background-color: #D0E1ED; }
"""


DARK_STYLESHEET = """
QWidget {
    background-color: #192633;
    color: #E1EAF2;
    font-size: 10pt;
    font-family: "Segoe UI", "Arial", sans-serif;
}
QDialog, QMainWindow {
    background-color: #192633;
}
QGroupBox {
    border: 1px solid #455B6E;
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 10px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}
QTabWidget::pane {
    border: 1px solid #455B6E;
    background-color: #243646;
}
QTabBar::tab {
    background: #30485B;
    border: 1px solid #455B6E;
    padding: 7px 14px;
}
QTabBar::tab:selected {
    background: #243646;
    border-bottom-color: #243646;
    color: #8EB9D8;
}
QTableWidget, QListWidget, QLineEdit, QTextEdit, QPlainTextEdit,
QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {
    background-color: #243646;
    color: #E1EAF2;
    border: 1px solid #455B6E;
    border-radius: 3px;
    selection-background-color: #3F6684;
    selection-color: #FFFFFF;
}
QTableWidget, QListWidget {
    alternate-background-color: #223342;
    gridline-color: #344A5D;
    outline: none;
}
QTableWidget::item, QListWidget::item {
    padding: 4px 6px;
}
QTableWidget::item:selected, QListWidget::item:selected {
    background-color: #3F6684;
    color: #FFFFFF;
}
QTableWidget::item:focus, QListWidget::item:focus {
    border: 1px solid #8EB9D8;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus,
QComboBox:focus, QDateEdit:focus, QSpinBox:focus,
QDoubleSpinBox:focus {
    border: 1px solid #8EB9D8;
}
QLabel { background-color: transparent; }
QHeaderView::section {
    background-color: #30485B;
    color: #E1EAF2;
    border: 0;
    border-right: 1px solid #455B6E;
    border-bottom: 1px solid #455B6E;
    padding: 7px 6px;
    font-weight: 600;
}
QPushButton {
    color: #E1EAF2;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #243646, stop:0.45 #3B5366,
                                stop:1 #2B4154);
    border: 1px solid #65839B;
    border-bottom: 2px solid #45667F;
    border-radius: 6px;
    padding: 6px 12px;
    min-height: 20px;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #243646, stop:1 #46647B);
    border-color: #9AC2DE;
}
QPushButton:pressed {
    background: #385A73;
    border: 1px solid #9AC2DE;
    padding-top: 7px;
    padding-bottom: 5px;
}
QPushButton:focus { border-color: #8EB9D8; }
QPushButton:disabled {
    color: #8D9EAB;
    background: #283846;
    border: 1px solid #455B6E;
}
QPushButton[destructive="true"] {
    color: #F0C8CD;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #243646, stop:1 #61424B);
    border: 1px solid #A87984;
    border-bottom: 2px solid #885E68;
}
QPushButton[destructive="true"]:hover { background: #75505A; }
QPushButton[destructive="true"]:pressed { background: #5C3B44; }
QPushButton[destructive="true"]:disabled {
    color: #A6A0A2;
    background: #283846;
    border: 1px solid #455B6E;
}
QMenuBar, QMenu { background-color: #192633; color: #E1EAF2; }
QMenu::item:selected { background-color: #46647B; }
"""


def apply_theme(app, mode: str = "system") -> None:
    """Apply light, dark, or system-selected storm-blue styling."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QGuiApplication

    if mode not in ("system", "light", "dark"):
        raise ValueError(f"Unknown theme mode: {mode}")
    if mode == "system":
        mode = (
            "dark" if QGuiApplication.styleHints().colorScheme()
            == Qt.ColorScheme.Dark else "light"
        )
    app.setStyleSheet(DARK_STYLESHEET if mode == "dark" else LIGHT_STYLESHEET)
