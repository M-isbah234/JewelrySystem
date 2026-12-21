"""
dashboard.py
------------
Landing screen shown when the app opens. Gives the owner an
at-a-glance view of the business: how much stock is on hand,
how many customers/investors are on file, and total sales.

This is read-only -- no editing happens here. It just summarizes
data that lives in the Stock / Sales / Contacts modules.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QGridLayout
)
from PyQt6.QtCore import Qt
from database import db_manager


class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(24, 20, 24, 20)
        self.layout.setSpacing(20)

        intro = QLabel("Overview of current stock, sales, and contacts.")
        intro.setStyleSheet("color: #6B7280; font-size: 13px;")
        self.layout.addWidget(intro)

        self.cards_grid = QGridLayout()
        self.cards_grid.setSpacing(16)
        self.layout.addLayout(self.cards_grid)
        self.layout.addStretch()

        self.refresh()

    def _make_card(self, label_text, value_text):
        card = QFrame()
        card.setObjectName("card")
        card.setMinimumHeight(90)
        v = QVBoxLayout(card)
        v.setContentsMargins(18, 16, 18, 16)
        v.setSpacing(6)

        value = QLabel(value_text)
        value.setObjectName("cardValue")
        label = QLabel(label_text)
        label.setObjectName("cardLabel")

        v.addWidget(value)
        v.addWidget(label)
        return card

    def refresh(self):
        """Re-pull summary numbers from the database and rebuild the cards.

        Called every time this page becomes visible, so numbers are
        always current even after edits made in other modules.
        """
        # Clear existing cards
        while self.cards_grid.count():
            item = self.cards_grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        summary = db_manager.get_dashboard_summary()

        cards = [
            ("Items in stock", str(summary["total_stock_items"])),
            ("Items sold", str(summary["total_sold_items"])),
            ("Total customers", str(summary["total_customers"])),
            ("Total investors", str(summary["total_investors"])),
            ("Total sales value", f"{summary['total_sales_amount']:,.0f}"),
            ("Stock weight (g)", f"{summary['total_stock_weight']:,.2f}"),
        ]

        for i, (label_text, value_text) in enumerate(cards):
            row, col = divmod(i, 3)
            self.cards_grid.addWidget(self._make_card(label_text, value_text), row, col)
