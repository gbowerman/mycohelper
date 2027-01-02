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


def apply_theme(app) -> None:
    """Apply MycoHelper's shared storm-blue appearance to the application."""
    app.setStyleSheet(LIGHT_STYLESHEET)
