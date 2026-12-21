"""
contacts.py
-----------
Unified management of customers and investors.

This module fixes the duplication problem in the old system.
Instead of separate "Customer Record" and "Investor Record" screens,
everything is here in one place. The "role" field (Customer/Investor/Both)
tells you which category each contact belongs to.

The contact can be a customer (they buy), an investor (they finance stock),
or both.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QTextEdit, QMessageBox
)
from PyQt6.QtCore import Qt
from database import db_manager


class ContactsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(24, 20, 24, 20)
        self.layout.setSpacing(16)

        # Title
        title = QLabel("Customers & Investors")
        title.setStyleSheet("font-size: 16px; font-weight: 600;")
        self.layout.addWidget(title)

        # Search row
        search_layout = QHBoxLayout()
        search_layout.setSpacing(8)

        search_layout.addWidget(QLabel("Search:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Name, phone, or email...")
        self.search_input.setMaximumWidth(300)
        self.search_input.textChanged.connect(self.on_search_changed)
        search_layout.addWidget(self.search_input)

        search_layout.addWidget(QLabel("Role:"))
        self.role_filter = QComboBox()
        self.role_filter.addItems(["All", "Customer", "Investor", "Both"])
        self.role_filter.setMaximumWidth(120)
        self.role_filter.currentTextChanged.connect(self.on_filter_changed)
        search_layout.addWidget(self.role_filter)

        search_layout.addStretch()

        add_btn = QPushButton("+ Add Contact")
        add_btn.setObjectName("primaryButton")
        add_btn.setMaximumWidth(120)
        add_btn.clicked.connect(self.on_add_contact)
        search_layout.addWidget(add_btn)

        self.layout.addLayout(search_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Role", "Phone", "Email"])
        self.table.setColumnHidden(0, True)  # hide ID (we use it for lookups but don't show it)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setColumnWidth(1, 250)
        self.table.setColumnWidth(2, 100)
        self.layout.addWidget(self.table)

        # Action buttons
        action_layout = QHBoxLayout()
        action_layout.setSpacing(8)

        view_btn = QPushButton("View / Edit")
        view_btn.clicked.connect(self.on_view_contact)
        action_layout.addWidget(view_btn)

        delete_btn = QPushButton("Deactivate")
        delete_btn.setObjectName("dangerButton")
        delete_btn.clicked.connect(self.on_delete_contact)
        action_layout.addWidget(delete_btn)

        action_layout.addStretch()
        self.layout.addLayout(action_layout)

        self.refresh()

    def refresh(self):
        """Reload the table from the database."""
        self.on_filter_changed()

    def on_search_changed(self):
        self.on_filter_changed()

    def on_filter_changed(self):
        role_filter = self.role_filter.currentText()
        search_text = self.search_input.text()
        
        rows = db_manager.get_contacts(
            role_filter=role_filter if role_filter != "All" else None,
            search_text=search_text,
            active_only=True
        )

        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(rows):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(row_data["id"])))
            self.table.setItem(row_idx, 1, QTableWidgetItem(row_data["name"]))
            self.table.setItem(row_idx, 2, QTableWidgetItem(row_data["role"]))
            self.table.setItem(row_idx, 3, QTableWidgetItem(row_data["phone"] or ""))
            self.table.setItem(row_idx, 4, QTableWidgetItem(row_data["email"] or ""))

    def on_add_contact(self):
        dialog = ContactDialog(mode="add")
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name, role, phone, email, address, notes = dialog.get_data()
            db_manager.add_contact(name, role, phone, email, address, notes)
            self.refresh()
            QMessageBox.information(self, "Success", "Contact added.")

    def on_view_contact(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Error", "Please select a contact.")
            return

        contact_id = int(self.table.item(selected_row, 0).text())
        row = db_manager.get_contact_by_id(contact_id)

        dialog = ContactDialog(mode="edit", data=row)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name, role, phone, email, address, notes = dialog.get_data()
            db_manager.update_contact(contact_id, name, role, phone, email, address, notes)
            self.refresh()
            QMessageBox.information(self, "Success", "Contact updated.")

    def on_delete_contact(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Error", "Please select a contact.")
            return

        contact_id = int(self.table.item(selected_row, 0).text())
        reply = QMessageBox.question(
            self, "Deactivate Contact",
            "This will hide the contact from future entries. Their past sales/investments remain in history.\n\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            db_manager.deactivate_contact(contact_id)
            self.refresh()
            QMessageBox.information(self, "Success", "Contact deactivated.")


class ContactDialog(QDialog):
    """Dialog to add or edit a single contact."""

    def __init__(self, mode="add", data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Contact" if mode == "add" else "Edit Contact")
        self.setMinimumWidth(450)
        self.mode = mode
        self.data = data

        layout = QFormLayout(self)

        self.name_input = QLineEdit()
        layout.addRow("Name:", self.name_input)

        self.role_input = QComboBox()
        self.role_input.addItems(["Customer", "Investor", "Both"])
        layout.addRow("Role:", self.role_input)

        self.phone_input = QLineEdit()
        layout.addRow("Phone:", self.phone_input)

        self.email_input = QLineEdit()
        layout.addRow("Email:", self.email_input)

        self.address_input = QLineEdit()
        layout.addRow("Address:", self.address_input)

        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(100)
        layout.addRow("Notes:", self.notes_input)

        if mode == "edit" and data:
            self.name_input.setText(data["name"])
            self.role_input.setCurrentText(data["role"])
            self.phone_input.setText(data["phone"] or "")
            self.email_input.setText(data["email"] or "")
            self.address_input.setText(data["address"] or "")
            self.notes_input.setText(data["notes"] or "")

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
        return (
            self.name_input.text(),
            self.role_input.currentText(),
            self.phone_input.text(),
            self.email_input.text(),
            self.address_input.text(),
            self.notes_input.toPlainText(),
        )
