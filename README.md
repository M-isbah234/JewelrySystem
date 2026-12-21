# Jewelry Management System

A professional desktop application for managing jewelry inventory, sales, customers, and investors.

## Features

- **Dashboard** — Overview of stock, sales, and contacts
- **Stock Management** — Track inventory with specifications (weight, diamonds, color stones, etc.)
- **Sales Record** — Log sales transactions linked to customers and investors
- **Unified Contacts** — Single place to manage customers and investors (fixes duplication)
- **Reports** — Sales summaries, customer-wise analysis, investor-wise analysis, inventory status
- **Settings** — Manage jewelry categories and backup/restore your database

## Requirements

- Python 3.8+
- PyQt6

## Installation

### For Development/Testing

1. Clone or download this project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

### For Client Distribution (Windows)

Convert the Python app to a standalone `.exe` using PyInstaller:

```bash
pip install pyinstaller
pyinstaller --onefile main.py
```

This creates a `dist/main.exe` file. You can:
- Email this single file to your client
- Give it on a USB drive
- Create an installer using Inno Setup (free)

The client just double-clicks the `.exe` — no Python installation needed.

## Database

- **Location:** `./data/jewelry.db` (SQLite, local file)
- **Backup:** Use Settings → Backup Database to save a copy
- **Restore:** Use Settings → Restore from Backup to recover from a backup

## Architecture

```
JewelrySystem/
├── main.py                      # Entry point
├── requirements.txt
├── database/
│   ├── __init__.py
│   └── db_manager.py            # All database logic (SQL queries)
├── ui/
│   ├── __init__.py
│   ├── main_window.py           # Main app window & navigation
│   ├── dashboard.py             # Dashboard page
│   ├── stock.py                 # Stock management page
│   ├── sales.py                 # Sales record page
│   ├── contacts.py              # Customers & investors page
│   ├── reports.py               # Reports page
│   └── settings.py              # Settings page
├── utils/
│   ├── __init__.py
│   └── theme.py                 # App styling (colors, fonts, etc.)
└── data/
    └── jewelry.db               # SQLite database (auto-created)
```

## How to Edit / Maintain

### Add a New Field to Stock Items

1. Open `database/db_manager.py`
2. Find the `CREATE TABLE IF NOT EXISTS stock` section
3. Add your new column
4. Update the `add_stock()` and `update_stock()` functions
5. Update the `StockItemDialog` in `ui/stock.py` to include the new field in the form
6. Update the `get_stock()` query to include the new field in results

**Example:** To add a "Making Charge" field:
- Add `making_charge REAL DEFAULT 0` to the table
- Add `making_charge` parameter to add_stock() and update_stock()
- Add a QDoubleSpinBox for making_charge in StockItemDialog

### Change the App's Appearance

All colors and fonts are in `utils/theme.py`. Edit the stylesheet there:
- `COLOR_PRIMARY` = navy header/button color
- `COLOR_ACCENT` = gold highlight (for jeweler branding)
- `FONT_FAMILY` = defaults to "Segoe UI" (Windows standard)

### Add a New Report

1. Add a query function in `database/db_manager.py` (e.g., `get_monthly_sales()`)
2. Add a method in `ui/reports.py` called `_show_monthly_sales()` that populates a table
3. Add the report name to the dropdown in the ReportsPage `__init__`
4. Connect it in the `refresh()` method

## User Guide

### Dashboard
- Displays summary statistics
- Click any navigation button to go to that section

### Stock
- **Add Item** — Register a new jewelry piece
  - Category, investor (who financed it), weight, diamonds, color stones, date added
- **Filter & Search** — Find items by category, date range, or keyword
- **Status** — Items are "In Stock" until sold; "Sold" items appear in Sales records

### Sales
- **Record Sale** — When you sell a stock item
  - Pick the item (only shows "In Stock" items)
  - Pick the customer
  - Specify investor (who had financed the stock)
  - Enter amount and date
  - Stock item's status automatically changes to "Sold"
- **Filter** — View sales by customer, investor, or date range

### Contacts
- **Add Contact** — Add a customer, investor, or both
  - Name, phone, email, address, notes
- **Search** — Find by name, phone, or email
- **Deactivate** — Soft-delete (hides from future entries, keeps history)

### Reports
- **Sales Summary** — All sales in a date range with total
- **Customer Wise** — Sales grouped per customer (total spent, last purchase)
- **Investor Wise** — Investment and sales activity per investor
- **Category Summary** — Stock and sales performance per category
- **Inventory Status** — Current in-stock items with full specs

### Settings
- **Categories** — Add/edit/delete jewelry types (Ring, Locket, etc.)
- **Backup** — Save database to USB or another folder
- **Restore** — Recover from a backup file

## Troubleshooting

**App won't start?**
- Make sure Python 3.8+ is installed: `python --version`
- Make sure PyQt6 is installed: `pip install PyQt6`

**Database issues?**
- The database file is at `./data/jewelry.db`
- Make sure the `data/` folder is writable
- If corrupted, restore from a recent backup

**Need to reset?**
- Delete `./data/jewelry.db` and restart the app (fresh database)

## Support

For bugs or feature requests, contact the developer.
