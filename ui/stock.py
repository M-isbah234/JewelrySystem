"""
stock.py
--------
Inventory management. Track each jewelry item with its specs:
weight, diamonds, color stones, etc.

Stock items can be assigned to an investor who financed them.
When a stock item is sold, it moves to a Sale record.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QTextEdit, QMessageBox, QDateEdit, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, QDate
from database import db_manager


class StockPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(24, 20, 24, 20)
        self.layout.setSpacing(16)

        # Title
        title = QLabel("Stock Inventory")
        title.setStyleSheet("font-size: 16px; font-weight: 600;")
        self.layout.addWidget(title)

        # Filter row
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(8)

        filter_layout.addWidget(QLabel("Category:"))
        self.category_filter = QComboBox()
        self.category_filter.addItem("All", None)
        self._populate_categories()
        self.category_filter.setMaximumWidth(150)
        self.category_filter.currentIndexChanged.connect(self.refresh)
        filter_layout.addWidget(self.category_filter)

        filter_layout.addWidget(QLabel("Status:"))
        self.status_filter = QComboBox()
        self.status_filter.addItems(["All", "In Stock", "Sold"])
        self.status_filter.setMaximumWidth(120)
        self.status_filter.currentTextChanged.connect(self.refresh)
        filter_layout.addWidget(self.status_filter)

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

        filter_layout.addWidget(QLabel("Search:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Item details...")
        self.search_input.setMaximumWidth(200)
        self.search_input.textChanged.connect(self.refresh)
        filter_layout.addWidget(self.search_input)

        filter_layout.addStretch()

        add_btn = QPushButton("+ Add Item")
        add_btn.setObjectName("primaryButton")
        add_btn.setMaximumWidth(120)
        add_btn.clicked.connect(self.on_add_item)
        filter_layout.addWidget(add_btn)

        self.layout.addLayout(filter_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(11)
        self.table.setHorizontalHeaderLabels([
            "ID", "Category", "Particular", "Investor", "G/wt", "PD/wt",
            "Diamond", "Solitaire", "Color Stone", "Date", "Status"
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
        view_btn.clicked.connect(self.on_view_item)
        action_layout.addWidget(view_btn)

        delete_btn = QPushButton("Delete")
        delete_btn.setObjectName("dangerButton")
        delete_btn.clicked.connect(self.on_delete_item)
        action_layout.addWidget(delete_btn)

        action_layout.addStretch()
        self.layout.addLayout(action_layout)

        self.refresh()

    def _populate_categories(self):
        """Fill the category dropdown with all defined categories."""
        categories = db_manager.get_categories()
        for cat in categories:
            self.category_filter.addItem(cat["name"], cat["id"])

    def refresh(self):
        """Reload the table based on current filters."""
        category_id = self.category_filter.currentData()
        status = self.status_filter.currentText()
        date_from = self.date_from.date().toString("yyyy-MM-dd")
        date_to = self.date_to.date().toString("yyyy-MM-dd")
        search_text = self.search_input.text()

        rows = db_manager.get_stock(
            category_id=category_id,
            status=status if status != "All" else None,
            date_from=date_from,
            date_to=date_to,
            search_text=search_text
        )

        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(rows):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(row_data["id"])))
            self.table.setItem(row_idx, 1, QTableWidgetItem(row_data["category_name"] or "—"))
            self.table.setItem(row_idx, 2, QTableWidgetItem(row_data["particular"] or ""))
            self.table.setItem(row_idx, 3, QTableWidgetItem(row_data["investor_name"] or "—"))
            self.table.setItem(row_idx, 4, QTableWidgetItem(f"{row_data['gross_weight']:.2f}"))
            self.table.setItem(row_idx, 5, QTableWidgetItem(f"{row_data['pd_weight']:.2f}"))
            self.table.setItem(row_idx, 6, QTableWidgetItem(f"{row_data['diamond']:.2f}"))
            self.table.setItem(row_idx, 7, QTableWidgetItem(f"{row_data['solitaire']:.2f}"))
            self.table.setItem(row_idx, 8, QTableWidgetItem(f"{row_data['colour_stone']:.2f}"))
            self.table.setItem(row_idx, 9, QTableWidgetItem(row_data["date_added"]))
            status_item = QTableWidgetItem(row_data["status"])
            if row_data["status"] == "In Stock":
                status_item.setBackground(__import__("PyQt6.QtGui", fromlist=["QColor"]).QColor("#E6F4E8"))
            self.table.setItem(row_idx, 10, status_item)

    def on_add_item(self):
        dialog = StockItemDialog(mode="add")
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            db_manager.add_stock(
                category_id=data["category_id"],
                investor_id=data["investor_id"],
                particular=data["particular"],
                gross_weight=data["gross_weight"],
                pd_weight=data["pd_weight"],
                diamond=data["diamond"],
                solitaire=data["solitaire"],
                colour_stone=data["colour_stone"],
                date_added=data["date_added"],
                remarks=data["remarks"]
            )
            self.refresh()
            QMessageBox.information(self, "Success", "Stock item added.")

    def on_view_item(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Error", "Please select an item.")
            return

        stock_id = int(self.table.item(selected_row, 0).text())
        row = db_manager.get_stock_by_id(stock_id)

        dialog = StockItemDialog(mode="edit", data=row)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            db_manager.update_stock(
                stock_id=stock_id,
                category_id=data["category_id"],
                investor_id=data["investor_id"],
                particular=data["particular"],
                gross_weight=data["gross_weight"],
                pd_weight=data["pd_weight"],
                diamond=data["diamond"],
                solitaire=data["solitaire"],
                colour_stone=data["colour_stone"],
                date_added=data["date_added"],
                remarks=data["remarks"]
            )
            self.refresh()
            QMessageBox.information(self, "Success", "Stock item updated.")

    def on_delete_item(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Error", "Please select an item.")
            return

        stock_id = int(self.table.item(selected_row, 0).text())
        reply = QMessageBox.question(
            self, "Delete Item",
            "This will permanently delete the stock item.\n\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            db_manager.delete_stock(stock_id)
            self.refresh()
            QMessageBox.information(self, "Success", "Stock item deleted.")


class StockItemDialog(QDialog):
    """Dialog to add or edit a stock item."""

    def __init__(self, mode="add", data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Stock Item" if mode == "add" else "Edit Stock Item")
        self.setMinimumWidth(500)
        self.mode = mode

        layout = QFormLayout(self)

        self.category_input = QComboBox()
        self.category_input.addItem("—", None)
        for cat in db_manager.get_categories():
            self.category_input.addItem(cat["name"], cat["id"])
        layout.addRow("Category:", self.category_input)

        self.investor_input = QComboBox()
        self.investor_input.addItem("—", None)
        for contact in db_manager.get_contacts(role_filter="Investor"):
            self.investor_input.addItem(contact["name"], contact["id"])
        layout.addRow("Investor:", self.investor_input)

        self.particular_input = QLineEdit()
        layout.addRow("Particular:", self.particular_input)

        self.gross_weight_input = QDoubleSpinBox()
        self.gross_weight_input.setDecimals(2)
        self.gross_weight_input.setMaximum(1000)
        layout.addRow("Gross Weight (g):", self.gross_weight_input)

        self.pd_weight_input = QDoubleSpinBox()
        self.pd_weight_input.setDecimals(2)
        self.pd_weight_input.setMaximum(1000)
        layout.addRow("PD Weight (g):", self.pd_weight_input)

        self.diamond_input = QDoubleSpinBox()
        self.diamond_input.setDecimals(2)
        self.diamond_input.setMaximum(100)
        layout.addRow("Diamond (ct):", self.diamond_input)

        self.solitaire_input = QDoubleSpinBox()
        self.solitaire_input.setDecimals(2)
        self.solitaire_input.setMaximum(100)
        layout.addRow("Solitaire (ct):", self.solitaire_input)

        self.colour_stone_input = QDoubleSpinBox()
        self.colour_stone_input.setDecimals(2)
        self.colour_stone_input.setMaximum(100)
        layout.addRow("Colour Stone (ct):", self.colour_stone_input)

        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        layout.addRow("Date Added:", self.date_input)

        self.remarks_input = QTextEdit()
        self.remarks_input.setMaximumHeight(80)
        layout.addRow("Remarks:", self.remarks_input)

        if mode == "edit" and data:
            self.category_input.setCurrentIndex(
                self.category_input.findData(data.get("category_id"))
            )
            self.investor_input.setCurrentIndex(
                self.investor_input.findData(data.get("investor_id"))
            )
            self.particular_input.setText(data.get("particular", ""))
            self.gross_weight_input.setValue(data.get("gross_weight", 0))
            self.pd_weight_input.setValue(data.get("pd_weight", 0))
            self.diamond_input.setValue(data.get("diamond", 0))
            self.solitaire_input.setValue(data.get("solitaire", 0))
            self.colour_stone_input.setValue(data.get("colour_stone", 0))
            self.date_input.setDate(QDate.fromString(data.get("date_added", ""), "yyyy-MM-dd"))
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
            "category_id": self.category_input.currentData(),
            "investor_id": self.investor_input.currentData(),
            "particular": self.particular_input.text(),
            "gross_weight": self.gross_weight_input.value(),
            "pd_weight": self.pd_weight_input.value(),
            "diamond": self.diamond_input.value(),
            "solitaire": self.solitaire_input.value(),
            "colour_stone": self.colour_stone_input.value(),
            "date_added": self.date_input.date().toString("yyyy-MM-dd"),
            "remarks": self.remarks_input.toPlainText(),
        }
