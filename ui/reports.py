"""
reports.py
----------
Analytics and business reports.

View sales by customer, investor, or category. See inventory
summaries. Understand the business at a glance.

All reports are read-only -- you view them here but edit the
underlying data in Stock, Sales, and Contacts modules.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QTableWidget, QTableWidgetItem, QDateEdit, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt, QDate
from database import db_manager


class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(24, 20, 24, 20)
        self.layout.setSpacing(16)

        # Title
        title = QLabel("Reports & Analytics")
        title.setStyleSheet("font-size: 16px; font-weight: 600;")
        self.layout.addWidget(title)

        # Report picker
        picker_layout = QHBoxLayout()
        picker_layout.setSpacing(8)

        picker_layout.addWidget(QLabel("Report:"))
        self.report_type = QComboBox()
        self.report_type.addItems([
            "Sales Summary",
            "Customer Wise",
            "Investor Wise",
            "Category Summary",
            "Inventory Status"
        ])
        self.report_type.setMaximumWidth(200)
        self.report_type.currentTextChanged.connect(self.on_report_changed)
        picker_layout.addWidget(self.report_type)

        picker_layout.addSpacing(20)

        # Date filters (shown for most reports)
        picker_layout.addWidget(QLabel("From:"))
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate(2000, 1, 1))
        self.date_from.setMaximumWidth(120)
        self.date_from.dateChanged.connect(self.refresh)
        picker_layout.addWidget(self.date_from)

        picker_layout.addWidget(QLabel("To:"))
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setMaximumWidth(120)
        self.date_to.dateChanged.connect(self.refresh)
        picker_layout.addWidget(self.date_to)

        picker_layout.addStretch()

        self.layout.addLayout(picker_layout)

        # Table
        self.table = QTableWidget()
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.layout.addWidget(self.table)

        self.refresh()

    def on_report_changed(self):
        """Update column headers and refresh table for the selected report type."""
        self.refresh()

    def refresh(self):
        """Load the selected report and populate the table."""
        report_type = self.report_type.currentText()

        if report_type == "Sales Summary":
            self._show_sales_report()
        elif report_type == "Customer Wise":
            self._show_customer_report()
        elif report_type == "Investor Wise":
            self._show_investor_report()
        elif report_type == "Category Summary":
            self._show_category_report()
        elif report_type == "Inventory Status":
            self._show_inventory_report()

    def _show_sales_report(self):
        """All sales in the selected date range."""
        date_from = self.date_from.date().toString("yyyy-MM-dd")
        date_to = self.date_to.date().toString("yyyy-MM-dd")
        rows = db_manager.get_sales_report(date_from=date_from, date_to=date_to)

        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Sale ID", "Date", "Customer", "Investor", "Item", "Amount", "Category"
        ])
        self.table.setColumnHidden(0, True)

        self.table.setRowCount(0)
        total_amount = 0
        for row_idx, row_data in enumerate(rows):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(row_data["id"])))
            self.table.setItem(row_idx, 1, QTableWidgetItem(row_data["sale_date"]))
            self.table.setItem(row_idx, 2, QTableWidgetItem(row_data["customer_name"] or "—"))
            self.table.setItem(row_idx, 3, QTableWidgetItem(row_data["investor_name"] or "—"))
            self.table.setItem(row_idx, 4, QTableWidgetItem(row_data["item_name"] or "—"))
            amount_item = QTableWidgetItem(f"{row_data['amount']:,.2f}")
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.table.setItem(row_idx, 5, amount_item)
            self.table.setItem(row_idx, 6, QTableWidgetItem(row_data["category_name"] or "—"))
            total_amount += row_data["amount"]

        # Summary row
        self.table.insertRow(self.table.rowCount())
        summary_row = self.table.rowCount() - 1
        summary_item = QTableWidgetItem(f"TOTAL: {total_amount:,.2f}")
        summary_item.setBackground(__import__("PyQt6.QtGui", fromlist=["QColor"]).QColor("#EDEFF2"))
        summary_item.setFont(__import__("PyQt6.QtGui", fromlist=["QFont"]).QFont("Segoe UI", 12, 600))
        self.table.setItem(summary_row, 5, summary_item)

    def _show_customer_report(self):
        """Sales grouped per customer."""
        rows = db_manager.get_customer_report()

        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "Customer", "Phone", "Total Purchases", "Total Spent", "Last Purchase"
        ])

        self.table.setRowCount(0)
        total_spent = 0
        for row_idx, row_data in enumerate(rows):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(row_data["name"]))
            self.table.setItem(row_idx, 1, QTableWidgetItem(row_data["phone"] or ""))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(row_data["total_purchases"])))
            spent_item = QTableWidgetItem(f"{row_data['total_spent']:,.2f}")
            spent_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.table.setItem(row_idx, 3, spent_item)
            self.table.setItem(row_idx, 4, QTableWidgetItem(row_data["last_purchase"] or "—"))
            total_spent += row_data["total_spent"]

        # Summary
        self.table.insertRow(self.table.rowCount())
        summary_row = self.table.rowCount() - 1
        summary_item = QTableWidgetItem(f"TOTAL: {total_spent:,.2f}")
        summary_item.setBackground(__import__("PyQt6.QtGui", fromlist=["QColor"]).QColor("#EDEFF2"))
        summary_item.setFont(__import__("PyQt6.QtGui", fromlist=["QFont"]).QFont("Segoe UI", 12, 600))
        self.table.setItem(summary_row, 3, summary_item)

    def _show_investor_report(self):
        """Investment and sales activity per investor."""
        rows = db_manager.get_investor_report()

        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Investor", "Phone", "Stock Items", "Total Weight", "Items Sold", "Sales Amount", "Avg Sale"
        ])

        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(rows):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(row_data["name"]))
            self.table.setItem(row_idx, 1, QTableWidgetItem(row_data["phone"] or ""))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(row_data["stock_items"])))
            weight_item = QTableWidgetItem(f"{row_data['total_weight']:,.2f}")
            weight_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.table.setItem(row_idx, 3, weight_item)
            self.table.setItem(row_idx, 4, QTableWidgetItem(str(row_data["items_sold"])))
            sales_item = QTableWidgetItem(f"{row_data['total_sales_amount']:,.2f}")
            sales_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.table.setItem(row_idx, 5, sales_item)
            avg_sale = (row_data['total_sales_amount'] / row_data['items_sold']
                       if row_data['items_sold'] > 0 else 0)
            avg_item = QTableWidgetItem(f"{avg_sale:,.2f}")
            avg_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.table.setItem(row_idx, 6, avg_item)

    def _show_category_report(self):
        """Stock and sales performance per category."""
        rows = db_manager.get_category_report()

        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "Category", "Total Items", "In Stock", "Sold", "Total Weight (g)"
        ])

        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(rows):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(row_data["name"]))
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(row_data["total_items"])))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(row_data["in_stock_count"])))
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(row_data["sold_count"])))
            weight_item = QTableWidgetItem(f"{row_data['total_weight']:,.2f}")
            weight_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.table.setItem(row_idx, 4, weight_item)

    def _show_inventory_report(self):
        """Current in-stock items."""
        rows = db_manager.get_inventory_report()

        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Item", "Category", "Investor", "G/wt", "PD/wt", "Diamond", "Solitaire", "Color Stone"
        ])

        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(rows):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(row_data["particular"] or "—"))
            self.table.setItem(row_idx, 1, QTableWidgetItem(row_data["category_name"] or "—"))
            self.table.setItem(row_idx, 2, QTableWidgetItem(row_data["investor_name"] or "—"))
            self.table.setItem(row_idx, 3, QTableWidgetItem(f"{row_data['gross_weight']:.2f}"))
            self.table.setItem(row_idx, 4, QTableWidgetItem(f"{row_data['pd_weight']:.2f}"))
            self.table.setItem(row_idx, 5, QTableWidgetItem(f"{row_data['diamond']:.2f}"))
            self.table.setItem(row_idx, 6, QTableWidgetItem(f"{row_data['solitaire']:.2f}"))
            self.table.setItem(row_idx, 7, QTableWidgetItem(f"{row_data['colour_stone']:.2f}"))
