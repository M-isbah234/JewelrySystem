"""
settings.py
-----------
App settings and maintenance tools.

Manage jewelry categories (Ring, Locket, Bangle, etc.) and
perform database backups.

Database backups are simple: copy the SQLite file to a safe
location (USB, another folder, etc.). Can be restored by
copying the file back.
"""

import os
import shutil
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, QMessageBox,
    QFileDialog
)
from PyQt6.QtCore import Qt
from database import db_manager


class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(24, 20, 24, 20)
        self.layout.setSpacing(20)

        # Title
        title = QLabel("Settings")
        title.setStyleSheet("font-size: 16px; font-weight: 600;")
        self.layout.addWidget(title)

        # ---- Categories section ----
        cat_title = QLabel("Jewelry Categories")
        cat_title.setStyleSheet("font-size: 14px; font-weight: 600; margin-top: 12px;")
        self.layout.addWidget(cat_title)

        cat_desc = QLabel("Define the types of jewelry you sell (Ring, Locket, Bangle, etc.).")
        cat_desc.setStyleSheet("color: #6B7280; font-size: 12px;")
        self.layout.addWidget(cat_desc)

        cat_toolbar = QHBoxLayout()
        cat_toolbar.setSpacing(8)

        add_cat_btn = QPushButton("+ Add Category")
        add_cat_btn.setObjectName("primaryButton")
        add_cat_btn.setMaximumWidth(130)
        add_cat_btn.clicked.connect(self.on_add_category)
        cat_toolbar.addWidget(add_cat_btn)

        cat_toolbar.addStretch()
        self.layout.addLayout(cat_toolbar)

        # Categories table
        self.cat_table = QTableWidget()
        self.cat_table.setColumnCount(2)
        self.cat_table.setHorizontalHeaderLabels(["ID", "Category Name"])
        self.cat_table.setColumnHidden(0, True)
        self.cat_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.cat_table.setMaximumHeight(250)
        self.cat_table.setAlternatingRowColors(True)
        self.layout.addWidget(self.cat_table)

        cat_action_layout = QHBoxLayout()
        cat_action_layout.setSpacing(8)

        edit_cat_btn = QPushButton("Edit")
        edit_cat_btn.clicked.connect(self.on_edit_category)
        cat_action_layout.addWidget(edit_cat_btn)

        del_cat_btn = QPushButton("Delete")
        del_cat_btn.setObjectName("dangerButton")
        del_cat_btn.clicked.connect(self.on_delete_category)
        cat_action_layout.addWidget(del_cat_btn)

        cat_action_layout.addStretch()
        self.layout.addLayout(cat_action_layout)

        # ---- Database section ----
        db_title = QLabel("Database")
        db_title.setStyleSheet("font-size: 14px; font-weight: 600; margin-top: 24px;")
        self.layout.addWidget(db_title)

        db_desc = QLabel("Back up your data to protect against loss. The database file is a single .db file that you can copy to a USB drive or another computer.")
        db_desc.setWordWrap(True)
        db_desc.setStyleSheet("color: #6B7280; font-size: 12px;")
        self.layout.addWidget(db_desc)

        db_layout = QHBoxLayout()
        db_layout.setSpacing(8)

        backup_btn = QPushButton("Backup Database")
        backup_btn.clicked.connect(self.on_backup_database)
        db_layout.addWidget(backup_btn)

        restore_btn = QPushButton("Restore from Backup")
        restore_btn.clicked.connect(self.on_restore_database)
        db_layout.addWidget(restore_btn)

        db_layout.addStretch()
        self.layout.addLayout(db_layout)

        # Status info
        status_frame_layout = QVBoxLayout()
        self.status_label = QLabel("Database file: " + self._get_db_path())
        self.status_label.setStyleSheet("color: #6B7280; font-size: 11px;")
        status_frame_layout.addWidget(self.status_label)
        self.layout.addLayout(status_frame_layout)

        self.layout.addStretch()

        self.refresh_categories()

    def _get_db_path(self):
        """Return the path to the database file."""
        from db_manager import DB_PATH
        return DB_PATH

    def refresh_categories(self):
        """Reload categories table."""
        categories = db_manager.get_categories()
        self.cat_table.setRowCount(0)

        for row_idx, cat in enumerate(categories):
            self.cat_table.insertRow(row_idx)
            self.cat_table.setItem(row_idx, 0, QTableWidgetItem(str(cat["id"])))
            self.cat_table.setItem(row_idx, 1, QTableWidgetItem(cat["name"]))

    def on_add_category(self):
        dialog = CategoryDialog(mode="add")
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name = dialog.get_name()
            if db_manager.add_category(name):
                self.refresh_categories()
                QMessageBox.information(self, "Success", "Category added.")
            else:
                QMessageBox.warning(self, "Error", "Category name already exists.")

    def on_edit_category(self):
        selected_row = self.cat_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Error", "Please select a category.")
            return

        cat_id = int(self.cat_table.item(selected_row, 0).text())
        cat_name = self.cat_table.item(selected_row, 1).text()

        dialog = CategoryDialog(mode="edit", name=cat_name)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_name = dialog.get_name()
            if db_manager.update_category(cat_id, new_name):
                self.refresh_categories()
                QMessageBox.information(self, "Success", "Category updated.")
            else:
                QMessageBox.warning(self, "Error", "Category name already exists.")

    def on_delete_category(self):
        selected_row = self.cat_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Error", "Please select a category.")
            return

        cat_id = int(self.cat_table.item(selected_row, 0).text())
        reply = QMessageBox.question(
            self, "Delete Category",
            "Stock items in this category will be updated to have no category.\n\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            db_manager.delete_category(cat_id)
            self.refresh_categories()
            QMessageBox.information(self, "Success", "Category deleted.")

    def on_backup_database(self):
        """Copy the database file to a user-selected location."""
        db_path = self._get_db_path()
        if not os.path.exists(db_path):
            QMessageBox.warning(self, "Error", "Database file not found.")
            return

        backup_path, _ = QFileDialog.getSaveFileName(
            self, "Save Backup", "jewelry_backup.db", "Database Files (*.db)"
        )
        if backup_path:
            try:
                shutil.copy2(db_path, backup_path)
                QMessageBox.information(self, "Success", f"Database backed up to:\n{backup_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Backup failed: {str(e)}")

    def on_restore_database(self):
        """Restore database from a backup file."""
        restore_path, _ = QFileDialog.getOpenFileName(
            self, "Select Backup File", "", "Database Files (*.db)"
        )
        if not restore_path:
            return

        reply = QMessageBox.question(
            self, "Restore Database",
            "This will REPLACE the current database with the backup.\n\nAll current data will be lost.\n\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        db_path = self._get_db_path()
        try:
            shutil.copy2(restore_path, db_path)
            QMessageBox.information(self, "Success", "Database restored. Please restart the application.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Restore failed: {str(e)}")


class CategoryDialog(QDialog):
    """Dialog to add or edit a category."""

    def __init__(self, mode="add", name="", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Category" if mode == "add" else "Edit Category")
        self.setMinimumWidth(350)

        layout = QFormLayout(self)

        self.name_input = QLineEdit()
        self.name_input.setText(name)
        layout.addRow("Category Name:", self.name_input)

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

    def get_name(self):
        return self.name_input.text().strip()
