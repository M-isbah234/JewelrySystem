"""
theme.py
--------
Single source of truth for the app's look.

The user asked for: sharp, professional, basic -- NOT fancy.
That means: flat colors, clean borders, no gradients, no rounded
bubble buttons, consistent spacing. Think "accounting software",
not "consumer app".

Everything is one Qt stylesheet (QSS, similar to CSS) applied once
in main.py. Change colors/fonts here and the whole app updates.
"""

# ---- Palette -----------------------------------------------------
# A restrained, professional palette. Navy for primary actions,
# neutral grays for structure, a single accent for warnings/danger.
COLOR_PRIMARY = "#1F3A5F"        # deep navy -- header, primary buttons
COLOR_PRIMARY_DARK = "#16293F"   # hover/pressed state
COLOR_ACCENT = "#C9A227"         # muted gold -- used very sparingly (brand touch for a jeweler)
COLOR_BG = "#F4F5F7"             # app background
COLOR_SURFACE = "#FFFFFF"        # cards, tables, inputs
COLOR_BORDER = "#D7DAE0"         # standard border
COLOR_TEXT = "#1E2430"           # primary text
COLOR_TEXT_MUTED = "#6B7280"     # secondary text
COLOR_DANGER = "#B3261E"         # delete / error actions
COLOR_DANGER_DARK = "#8C1D17"
COLOR_SUCCESS = "#2E7D32"        # in-stock / positive status

FONT_FAMILY = "Segoe UI"  # ships with Windows; clean and standard

STYLESHEET = f"""
* {{
    font-family: '{FONT_FAMILY}';
    font-size: 13px;
    color: {COLOR_TEXT};
}}

QMainWindow, QWidget#centralWidget {{
    background-color: {COLOR_BG};
}}

/* ---------- Sidebar navigation ---------- */
QWidget#sidebar {{
    background-color: {COLOR_PRIMARY};
    min-width: 200px;
    max-width: 200px;
}}

QLabel#sidebarTitle {{
    color: #FFFFFF;
    font-size: 16px;
    font-weight: 600;
    padding: 18px 16px 4px 16px;
}}

QLabel#sidebarSubtitle {{
    color: #B7C2D1;
    font-size: 11px;
    padding: 0px 16px 16px 16px;
}}

QPushButton#navButton {{
    background-color: transparent;
    color: #DCE3EC;
    border: none;
    text-align: left;
    padding: 12px 18px;
    font-size: 13px;
    border-left: 3px solid transparent;
}}

QPushButton#navButton:hover {{
    background-color: {COLOR_PRIMARY_DARK};
    color: #FFFFFF;
}}

QPushButton#navButton:checked {{
    background-color: {COLOR_PRIMARY_DARK};
    color: #FFFFFF;
    border-left: 3px solid {COLOR_ACCENT};
    font-weight: 600;
}}

/* ---------- Top bar ---------- */
QWidget#topBar {{
    background-color: {COLOR_SURFACE};
    border-bottom: 1px solid {COLOR_BORDER};
    min-height: 48px;
    max-height: 48px;
}}

QLabel#pageTitle {{
    font-size: 16px;
    font-weight: 600;
    color: {COLOR_TEXT};
    padding-left: 20px;
}}

/* ---------- Cards / panels ---------- */
QFrame#card {{
    background-color: {COLOR_SURFACE};
    border: 1px solid {COLOR_BORDER};
    border-radius: 4px;
}}

QLabel#cardValue {{
    font-size: 22px;
    font-weight: 600;
    color: {COLOR_PRIMARY};
}}

QLabel#cardLabel {{
    font-size: 12px;
    color: {COLOR_TEXT_MUTED};
}}

/* ---------- Inputs ---------- */
QLineEdit, QComboBox, QDateEdit, QTextEdit, QDoubleSpinBox, QSpinBox {{
    background-color: {COLOR_SURFACE};
    border: 1px solid {COLOR_BORDER};
    border-radius: 3px;
    padding: 6px 8px;
    min-height: 18px;
}}

QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QTextEdit:focus,
QDoubleSpinBox:focus, QSpinBox:focus {{
    border: 1px solid {COLOR_PRIMARY};
}}

QComboBox::drop-down {{
    border: none;
    width: 22px;
}}

QLabel#fieldLabel {{
    font-size: 12px;
    color: {COLOR_TEXT_MUTED};
    font-weight: 600;
    padding-top: 4px;
}}

/* ---------- Buttons ---------- */
QPushButton {{
    background-color: {COLOR_SURFACE};
    border: 1px solid {COLOR_BORDER};
    border-radius: 3px;
    padding: 7px 16px;
    color: {COLOR_TEXT};
}}

QPushButton:hover {{
    background-color: #ECEFF3;
}}

QPushButton#primaryButton {{
    background-color: {COLOR_PRIMARY};
    color: #FFFFFF;
    border: none;
    font-weight: 600;
}}

QPushButton#primaryButton:hover {{
    background-color: {COLOR_PRIMARY_DARK};
}}

QPushButton#dangerButton {{
    background-color: {COLOR_SURFACE};
    color: {COLOR_DANGER};
    border: 1px solid {COLOR_DANGER};
}}

QPushButton#dangerButton:hover {{
    background-color: {COLOR_DANGER};
    color: #FFFFFF;
}}

/* ---------- Tables ---------- */
QTableWidget {{
    background-color: {COLOR_SURFACE};
    border: 1px solid {COLOR_BORDER};
    gridline-color: #ECEEF1;
    selection-background-color: #E3EAF3;
    selection-color: {COLOR_TEXT};
    alternate-background-color: #FAFBFC;
}}

QHeaderView::section {{
    background-color: #EDEFF2;
    color: {COLOR_TEXT};
    padding: 8px;
    border: none;
    border-right: 1px solid {COLOR_BORDER};
    border-bottom: 1px solid {COLOR_BORDER};
    font-weight: 600;
    font-size: 12px;
}}

QTableWidget::item {{
    padding: 4px 6px;
}}

/* ---------- Tabs (used inside some forms) ---------- */
QTabWidget::pane {{
    border: 1px solid {COLOR_BORDER};
    background: {COLOR_SURFACE};
}}

QTabBar::tab {{
    background: #EDEFF2;
    padding: 8px 16px;
    border: 1px solid {COLOR_BORDER};
    border-bottom: none;
}}

QTabBar::tab:selected {{
    background: {COLOR_SURFACE};
    font-weight: 600;
}}

/* ---------- Status badges (built from QLabel in code) ---------- */
QLabel#statusInStock {{
    background-color: #E6F4E8;
    color: {COLOR_SUCCESS};
    border-radius: 3px;
    padding: 2px 8px;
    font-weight: 600;
    font-size: 11px;
}}

QLabel#statusSold {{
    background-color: #F1F2F4;
    color: {COLOR_TEXT_MUTED};
    border-radius: 3px;
    padding: 2px 8px;
    font-weight: 600;
    font-size: 11px;
}}

/* ---------- Scrollbars (kept minimal) ---------- */
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
}}

QScrollBar::handle:vertical {{
    background: #C7CBD3;
    border-radius: 4px;
    min-height: 24px;
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QMessageBox {{
    background-color: {COLOR_SURFACE};
}}
"""
