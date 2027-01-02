"""Shared pale storm-blue palette for MycoHelper's Qt widgets."""

LIGHT_STYLESHEET = """
QWidget {
    background-color: #F1F5F8;
    color: #273747;
    font-size: 10pt;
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
QHeaderView::section {
    background-color: #DFE9F1;
    color: #273747;
    border: 0;
    border-right: 1px solid #CAD6E0;
    border-bottom: 1px solid #CAD6E0;
    padding: 5px;
}
QPushButton {
    background-color: #DFE9F1;
    color: #273747;
    border: 1px solid #B1C5D4;
    border-radius: 5px;
    padding: 5px 10px;
}
QPushButton:hover { background-color: #D0E1ED; }
QPushButton:pressed { background-color: #B7D0E1; }
QPushButton:disabled { color: #82919D; background-color: #E9EEF2; }
QMenuBar, QMenu { background-color: #F1F5F8; color: #273747; }
QMenu::item:selected { background-color: #D0E1ED; }
"""


def apply_theme(app) -> None:
    """Apply MycoHelper's shared storm-blue appearance to the application."""
    app.setStyleSheet(LIGHT_STYLESHEET)
