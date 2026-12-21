"""
main_window.py
--------------
The app's main window. Houses the sidebar navigation and
the pages (Dashboard, Stock, Sales, Contacts, Reports, Settings).

Clicking a nav button switches which page is shown.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel,
    QStackedWidget, QFrame
)
from PyQt6.QtCore import Qt
from ui.dashboard import DashboardPage
from ui.stock import StockPage
from ui.sales import SalesPage
from ui.contacts import ContactsPage
from ui.reports import ReportsPage
from ui.settings import SettingsPage


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Jewelry Management System")
        self.setMinimumSize(1400, 850)

        # Central widget
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ---- Sidebar ----
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setMaximumWidth(200)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # App title in sidebar
        title = QLabel("Ibrahim Soni")
        title.setObjectName("sidebarTitle")
        sidebar_layout.addWidget(title)

        subtitle = QLabel("Jewellery")
        subtitle.setObjectName("sidebarSubtitle")
        sidebar_layout.addWidget(subtitle)

        # Nav buttons (one per page)
        self.nav_buttons = {}
        self.pages = {}

        nav_items = [
            ("Dashboard", DashboardPage),
            ("Stock", StockPage),
            ("Sales", SalesPage),
            ("Contacts", ContactsPage),
            ("Reports", ReportsPage),
            ("Settings", SettingsPage),
        ]

        for page_name, page_class in nav_items:
            btn = QPushButton(page_name)
            btn.setObjectName("navButton")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, name=page_name: self.switch_page(name))
            self.nav_buttons[page_name] = btn
            sidebar_layout.addWidget(btn)

            # Instantiate the page (it will be added to the stacked widget)
            self.pages[page_name] = page_class()

        sidebar_layout.addStretch()

        main_layout.addWidget(sidebar)

        # ---- Content area ----
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Top bar with page title (this changes per page)
        self.top_bar = QFrame()
        self.top_bar.setObjectName("topBar")
        top_bar_layout = QHBoxLayout(self.top_bar)
        top_bar_layout.setContentsMargins(0, 0, 0, 0)

        self.page_title = QLabel("Dashboard")
        self.page_title.setObjectName("pageTitle")
        top_bar_layout.addWidget(self.page_title)

        content_layout.addWidget(self.top_bar)

        # Stacked widget holds all pages; only one is visible at a time
        self.stack = QStackedWidget()
        for page_name, page_obj in self.pages.items():
            self.stack.addWidget(page_obj)

        content_layout.addWidget(self.stack)

        main_layout.addWidget(content)

        # Show Dashboard by default
        self.switch_page("Dashboard")

    def switch_page(self, page_name):
        """Switch to a different page and highlight the corresponding nav button."""
        # Update top bar title
        self.page_title.setText(page_name)

        # Deselect all nav buttons, then select the clicked one
        for btn_name, btn in self.nav_buttons.items():
            btn.setChecked(btn_name == page_name)

        # Show the corresponding page
        page_obj = self.pages[page_name]
        self.stack.setCurrentWidget(page_obj)

        # Refresh the page if it has a refresh method
        # (dashboard, contacts, stock, sales, reports all have refresh)
        if hasattr(page_obj, 'refresh'):
            page_obj.refresh()
