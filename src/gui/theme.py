"""Red and white school colours, applied to the whole app."""
RED = "#B71C1C"
DARK_RED = "#7F0000"
LIGHT_RED = "#FDECEA"

STYLE = f"""
QWidget {{ background-color: white; color: #222222; }}
QPushButton {{ background-color: {RED}; color: white; border: none;
               padding: 6px 14px; border-radius: 4px; }}
QPushButton:hover {{ background-color: {DARK_RED}; }}
QPushButton:disabled {{ background-color: #CCCCCC; color: #777777; }}
QLineEdit, QComboBox, QDateEdit, QSpinBox, QPlainTextEdit {{
    border: 1px solid #BBBBBB; border-radius: 3px; padding: 3px; }}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QSpinBox:focus,
QPlainTextEdit:focus {{ border: 1px solid {RED}; }}
QTabBar::tab {{ background: {LIGHT_RED}; padding: 8px 16px; border: 1px solid #DDDDDD; }}
QTabBar::tab:selected {{ background: {RED}; color: white; }}
QHeaderView::section {{ background-color: {RED}; color: white; padding: 4px; border: none; }}
QTableWidget {{ gridline-color: #EEEEEE; selection-background-color: {RED};
                selection-color: white; }}
QMenuBar {{ background-color: {RED}; color: white; }}
QMenuBar::item:selected {{ background-color: {DARK_RED}; }}
QMenu {{ background-color: white; color: #222222; }}
QMenu::item:selected {{ background-color: {RED}; color: white; }}
QToolBar {{ background-color: {LIGHT_RED}; border: none; }}
QStatusBar {{ background-color: {LIGHT_RED}; }}
"""