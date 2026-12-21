"""
sales.py
--------
Record when a stock item is sold to a customer.

When you create a sale:
1. Pick a stock item that's "In Stock"
2. Pick the customer who is buying it
3. Specify the investor (who financed the original stock)
4. Enter the sale amount and date
5. The stock item's status automatically changes to "Sold"

If you delete a sale, the item goes back to "In Stock".
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QTextEdit, QMessageBox, QDateEdit, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, QDate
from database import db_manager


class SalesPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(24, 20, 24, 20)
        self.layout.setSpacing(16)

        # Title
        title = QLabel("Sales Record")
        title.setStyleSheet("font-size: 16px; font-weight: 600;")
        self.layout.addWidget(title)

        # Filter row
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(8)

        filter_layout.addWidget(QLabel("Customer:"))
        self.customer_filter = QComboBox()
        self.customer_filter.addItem("All", None)
        self._populate_customers()
        self.customer_filter.setMaximumWidth(180)
        self.customer_filter.currentIndexChanged.connect(self.refresh)
        filter_layout.addWidget(self.customer_filter)

        filter_layout.addWidget(QLabel("Investor:"))
        self.investor_filter = QComboBox()
        self.investor_filter.addItem("All", None)
        self._populate_investors()
        self.investor_filter.setMaximumWidth(180)
        self.investor_filter.currentIndexChanged.connect(self.refresh)
        filter_layout.addWidget(self.investor_filter)

        filter_layout.addWidget(QLabel("Date from:"))
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate(2000, 1, 1))
        self.date_from.setMaximumWidth(120)
        self.date_from.dateChanged.connect(self.refresh)
        filter_layout.addWidget(self.date_from)

        filter_layout.addWidget(QLabel("To:"))
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setMaximumWidth(120)
        self.date_to.dateChanged.connect(self.refresh)
        filter_layout.addWidget(self.date_to)

        filter_layout.addStretch()

        add_btn = QPushButton("+ Record Sale")
        add_btn.setObjectName("primaryButton")
        add_btn.setMaximumWidth(140)
        add_btn.clicked.connect(self.on_add_sale)
        filter_layout.addWidget(add_btn)

        self.layout.addLayout(filter_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Customer", "Investor", "Item", "Date", "Amount", "Category", "Remarks"
        ])
        self.table.setColumnHidden(0, True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.layout.addWidget(self.table)

        # Action buttons
        action_layout = QHBoxLayout()
        action_layout.setSpacing(8)

        view_btn = QPushButton("View / Edit")
        view_btn.clicked.connect(self.on_view_sale)
        action_layout.addWidget(view_btn)

        delete_btn = QPushButton("Delete")
        delete_btn.setObjectName("dangerButton")
        delete_btn.clicked.connect(self.on_delete_sale)
        action_layout.addWidget(delete_btn)

        action_layout.addStretch()
        self.layout.addLayout(action_layout)

        self.refresh()

    def _populate_customers(self):
        """Fill customer dropdown."""
        for contact in db_manager.get_contacts(role_filter="Customer"):
            self.customer_filter.addItem(contact["name"], contact["id"])

    def _populate_investors(self):
        """Fill investor dropdown."""
        for contact in db_manager.get_contacts(role_filter="Investor"):
            self.investor_filter.addItem(contact["name"], contact["id"])

    def refresh(self):
        """Reload table based on filters."""
        customer_id = self.customer_filter.currentData()
        investor_id = self.investor_filter.currentData()
        date_from = self.date_from.date().toString("yyyy-MM-dd")
        date_to = self.date_to.date().toString("yyyy-MM-dd")

        rows = db_manager.get_sales(
            customer_id=customer_id,
            investor_id=investor_id,
            date_from=date_from,
            date_to=date_to
        )

        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(rows):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(row_data["id"])))
            self.table.setItem(row_idx, 1, QTableWidgetItem(row_data["customer_name"] or "—"))
            self.table.setItem(row_idx, 2, QTableWidgetItem(row_data["investor_name"] or "—"))
            self.table.setItem(row_idx, 3, QTableWidgetItem(row_data["item_name"] or "—"))
            self.table.setItem(row_idx, 4, QTableWidgetItem(row_data["sale_date"]))
            amount_item = QTableWidgetItem(f"{row_data['amount']:,.2f}")
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.table.setItem(row_idx, 5, amount_item)
            self.table.setItem(row_idx, 6, QTableWidgetItem(row_data["category_name"] or "—"))
            self.table.setItem(row_idx, 7, QTableWidgetItem(row_data["remarks"] or ""))

    def on_add_sale(self):
        dialog = SaleDialog(mode="add")
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            db_manager.add_sale(
                stock_id=data["stock_id"],
                customer_id=data["customer_id"],
                investor_id=data["investor_id"],
                sale_date=data["sale_date"],
                amount=data["amount"],
                remarks=data["remarks"]
            )
            self.refresh()
            QMessageBox.information(self, "Success", "Sale recorded.")

    def on_view_sale(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Error", "Please select a sale.")
            return

        sale_id = int(self.table.item(selected_row, 0).text())
        row = db_manager.get_sale_by_id(sale_id)

        dialog = SaleDialog(mode="edit", data=row)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            db_manager.update_sale(
                sale_id=sale_id,
                customer_id=data["customer_id"],
                investor_id=data["investor_id"],
                sale_date=data["sale_date"],
                amount=data["amount"],
                remarks=data["remarks"]
            )
            self.refresh()
            QMessageBox.information(self, "Success", "Sale updated.")

    def on_delete_sale(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Error", "Please select a sale.")
            return

        sale_id = int(self.table.item(selected_row, 0).text())
        reply = QMessageBox.question(
            self, "Delete Sale",
            "This will remove the sale and return the item to inventory.\n\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            db_manager.delete_sale(sale_id)
            self.refresh()
            QMessageBox.information(self, "Success", "Sale deleted.")


class SaleDialog(QDialog):
    """Dialog to add or edit a sale."""

    def __init__(self, mode="add", data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Record Sale" if mode == "add" else "Edit Sale")
        self.setMinimumWidth(500)
        self.mode = mode

        layout = QFormLayout(self)

        self.stock_input = QComboBox()
        self.stock_input.addItem("—", None)
        for item in db_manager.get_available_stock_for_sale():
            label = f"{item['particular']} ({item['category_name'] or 'No Category'})"
            self.stock_input.addItem(label, item["id"])
        layout.addRow("Stock Item:", self.stock_input)

        self.customer_input = QComboBox()
        self.customer_input.addItem("—", None)
        for contact in db_manager.get_contacts(role_filter="Customer"):
            self.customer_input.addItem(contact["name"], contact["id"])
        layout.addRow("Customer:", self.customer_input)

        self.investor_input = QComboBox()
        self.investor_input.addItem("—", None)
        for contact in db_manager.get_contacts(role_filter="Investor"):
            self.investor_input.addItem(contact["name"], contact["id"])
        layout.addRow("Investor:", self.investor_input)

        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        layout.addRow("Sale Date:", self.date_input)

        self.amount_input = QDoubleSpinBox()
        self.amount_input.setDecimals(2)
        self.amount_input.setMaximum(1000000)
        layout.addRow("Amount:", self.amount_input)

        self.remarks_input = QTextEdit()
        self.remarks_input.setMaximumHeight(80)
        layout.addRow("Remarks:", self.remarks_input)

        if mode == "edit" and data:
            self.stock_input.setCurrentIndex(
                self.stock_input.findData(data.get("stock_id"))
            )
            self.customer_input.setCurrentIndex(
                self.customer_input.findData(data.get("customer_id"))
            )
            self.investor_input.setCurrentIndex(
                self.investor_input.findData(data.get("investor_id"))
            )
            self.date_input.setDate(QDate.fromString(data.get("sale_date", ""), "yyyy-MM-dd"))
            self.amount_input.setValue(data.get("amount", 0))
            self.remarks_input.setText(data.get("remarks", ""))

        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.setObjectName("primaryButton")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addStretch()
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow(button_layout)

    def get_data(self):
        return {
            "stock_id": self.stock_input.currentData(),
            "customer_id": self.customer_input.currentData(),
            "investor_id": self.investor_input.currentData(),
            "sale_date": self.date_input.date().toString("yyyy-MM-dd"),
            "amount": self.amount_input.value(),
            "remarks": self.remarks_input.toPlainText(),
        }
