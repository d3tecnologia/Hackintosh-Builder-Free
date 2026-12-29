import os

ACCENT = "#0A72E8"
_ASSETS = os.path.join(os.path.dirname(__file__), "assets")
CHEVRON = os.path.join(_ASSETS, "chevron.svg").replace("\\", "/")
CHECK = os.path.join(_ASSETS, "check.svg").replace("\\", "/")

STYLESHEET = f"""
QWidget {{
    font-size: 14px;
    color: #1d1d1f;
}}
QMainWindow, #content {{
    background: #ffffff;
}}
#sidebar {{
    background: #f5f5f7;
    border-right: 1px solid #e3e3e8;
}}
#appTitle {{
    font-size: 17px;
    font-weight: 600;
    padding: 4px 0 0 0;
}}
#appVersion {{
    color: #86868b;
    font-size: 12px;
}}
#stepList {{
    background: transparent;
    border: none;
    outline: none;
}}
#stepList::item {{
    padding: 10px 12px;
    border-radius: 8px;
    margin: 2px 0;
    color: #1d1d1f;
}}
#stepList::item:selected {{
    background: {ACCENT};
    color: #ffffff;
}}
#stepList::item:disabled {{
    color: #a1a1a6;
}}
#pageTitle {{
    font-size: 26px;
    font-weight: 700;
}}
#pageSubtitle {{
    color: #6e6e73;
    font-size: 14px;
}}
#footer {{
    border-top: 1px solid #e3e3e8;
    background: #ffffff;
}}
QPushButton {{
    padding: 8px 18px;
    border-radius: 8px;
    border: 1px solid #d2d2d7;
    background: #ffffff;
}}
QPushButton:hover {{
    background: #f5f5f7;
}}
QPushButton:disabled {{
    color: #a1a1a6;
    border-color: #e3e3e8;
}}
QPushButton#primary {{
    background: {ACCENT};
    color: #ffffff;
    border: 1px solid {ACCENT};
    font-weight: 600;
}}
QPushButton#primary:hover {{
    background: #0860c4;
}}
QPushButton#primary:disabled {{
    background: #b9d4f5;
    border-color: #b9d4f5;
}}
#dropZone {{
    border: 2px dashed #c7c7cc;
    border-radius: 14px;
    background: #fafafa;
}}
#dropZone[hover="true"] {{
    border-color: {ACCENT};
    background: #eef5fe;
}}
#card {{
    border: 1px solid #e3e3e8;
    border-radius: 12px;
    background: #ffffff;
}}
#cardTitle {{
    font-weight: 600;
    color: #6e6e73;
    font-size: 12px;
}}
#banner {{
    border-radius: 10px;
    padding: 10px 14px;
}}
#banner[kind="error"] {{
    background: #fdecea;
    color: #a1150c;
}}
#banner[kind="warn"] {{
    background: #fff6e0;
    color: #7a5200;
}}
#banner[kind="ok"] {{
    background: #e8f7ec;
    color: #146c2e;
}}
QComboBox {{
    padding: 6px 30px 6px 10px;
    border: 1px solid #d2d2d7;
    border-radius: 8px;
    background: #ffffff;
    color: #1d1d1f;
    min-height: 20px;
}}
QComboBox:hover {{
    border-color: #a1a1a6;
}}
QComboBox:disabled {{
    color: #a1a1a6;
    background: #f5f5f7;
}}
QComboBox::drop-down {{
    border: none;
    width: 28px;
}}
QComboBox::down-arrow {{
    image: url("{CHEVRON}");
    width: 12px;
    height: 8px;
}}
QComboBox QAbstractItemView {{
    background: #ffffff;
    color: #1d1d1f;
    border: 1px solid #d2d2d7;
    outline: none;
    padding: 4px;
    selection-background-color: {ACCENT};
    selection-color: #ffffff;
}}
QComboBox QAbstractItemView::item {{
    min-height: 26px;
    padding: 2px 8px;
}}
QComboBox QAbstractItemView::item:hover, QComboBox QAbstractItemView::item:selected {{
    background: {ACCENT};
    color: #ffffff;
}}
QLineEdit, QPlainTextEdit, QTextEdit {{
    background: #ffffff;
    color: #1d1d1f;
    border: 1px solid #d2d2d7;
    border-radius: 8px;
    padding: 6px 8px;
    selection-background-color: {ACCENT};
    selection-color: #ffffff;
}}
QLineEdit:focus, QPlainTextEdit:focus {{
    border-color: {ACCENT};
}}
QCheckBox, QRadioButton {{
    background: transparent;
    spacing: 8px;
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border: 1.5px solid #a1a1a6;
    border-radius: 4px;
    background: #ffffff;
}}
QCheckBox::indicator:hover {{
    border-color: {ACCENT};
}}
QCheckBox::indicator:checked {{
    background: {ACCENT};
    border-color: {ACCENT};
    image: url("{CHECK}");
}}
QCheckBox::indicator:disabled {{
    background: #f0f0f2;
    border-color: #d2d2d7;
}}
QCheckBox::indicator:checked:disabled {{
    background: #b9d4f5;
    border-color: #b9d4f5;
}}
QMenu, QToolTip {{
    background: #ffffff;
    color: #1d1d1f;
    border: 1px solid #d2d2d7;
}}
QMenu::item:selected {{
    background: {ACCENT};
    color: #ffffff;
}}
QMessageBox, QDialog, QFileDialog {{
    background: #ffffff;
}}
QProgressBar {{
    border: none;
    border-radius: 4px;
    background: #e8e8ed;
    height: 8px;
    text-align: center;
    color: transparent;
}}
QProgressBar::chunk {{
    border-radius: 4px;
    background: {ACCENT};
}}
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 2px;
}}
QScrollBar::handle:vertical {{
    background: #c7c7cc;
    border-radius: 3px;
    min-height: 30px;
}}
QScrollBar::add-line, QScrollBar::sub-line {{
    height: 0px;
}}
QScrollBar::add-page, QScrollBar::sub-page {{
    background: transparent;
}}
#transparent {{
    background: transparent;
}}
QScrollArea {{
    border: none;
    background: transparent;
}}
"""
