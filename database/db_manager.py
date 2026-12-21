"""
db_manager.py
--------------
Central database access layer for the Jewelry Management System.

Every query in the application goes through this file. This keeps
SQL out of the UI code, so the database structure can change later
without touching any screen.

Database: SQLite (single local file, no server required)
"""

import sqlite3
import os
from datetime import datetime

# The database file lives next to this script, inside a "data" folder.
# This keeps things tidy and makes it obvious where the data is stored.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "jewelry.db")


def get_connection():
    """Open a new connection to the database.

    A fresh connection per call keeps things simple and avoids
    threading issues with PyQt's event loop.
    """
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us access columns by name
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database():
    """Create all tables if they do not already exist.

    Safe to call every time the app starts -- it will not
    overwrite existing data.
    """
    conn = get_connection()
    cur = conn.cursor()

    # Contacts: a single unified table for both customers and investors.
    # The "role" column tells us which one (or both) a contact is.
    # This is the fix for the duplication problem in the old system,
    # where customers and investors were managed in separate places.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('Customer', 'Investor', 'Both')),
            phone TEXT,
            email TEXT,
            address TEXT,
            notes TEXT,
            created_at TEXT NOT NULL,
            is_active INTEGER NOT NULL DEFAULT 1
        )
    """)

    # Categories: jewelry types (Ring, Locket, Bangle, etc).
    # Kept in its own table so the user can add/edit/remove categories
    # later without touching code.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """)

    # Stock: every jewelry item currently in inventory.
    # investor_id links to the contact who financed/owns this stock item.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER,
            investor_id INTEGER,
            particular TEXT,
            gross_weight REAL DEFAULT 0,
            pd_weight REAL DEFAULT 0,
            diamond REAL DEFAULT 0,
            solitaire REAL DEFAULT 0,
            colour_stone REAL DEFAULT 0,
            date_added TEXT NOT NULL,
            remarks TEXT,
            status TEXT NOT NULL DEFAULT 'In Stock' CHECK(status IN ('In Stock', 'Sold')),
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
            FOREIGN KEY (investor_id) REFERENCES contacts(id) ON DELETE SET NULL
        )
    """)

    # Sales: records a stock item being sold to a customer.
    # Linking to stock_id means weight/diamond/etc. don't need to be
    # re-entered -- they are pulled from the original stock record.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_id INTEGER,
            customer_id INTEGER,
            investor_id INTEGER,
            sale_date TEXT NOT NULL,
            amount REAL DEFAULT 0,
            remarks TEXT,
            FOREIGN KEY (stock_id) REFERENCES stock(id) ON DELETE SET NULL,
            FOREIGN KEY (customer_id) REFERENCES contacts(id) ON DELETE SET NULL,
            FOREIGN KEY (investor_id) REFERENCES contacts(id) ON DELETE SET NULL
        )
    """)

    conn.commit()
    conn.close()


# ---------------------------------------------------------------------
# CONTACTS (Customers / Investors -- unified)
# ---------------------------------------------------------------------

def add_contact(name, role, phone="", email="", address="", notes=""):
    conn = get_connection()
    conn.execute(
        """INSERT INTO contacts (name, role, phone, email, address, notes, created_at, is_active)
           VALUES (?, ?, ?, ?, ?, ?, ?, 1)""",
        (name, role, phone, email, address, notes, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def update_contact(contact_id, name, role, phone, email, address, notes):
    conn = get_connection()
    conn.execute(
        """UPDATE contacts SET name=?, role=?, phone=?, email=?, address=?, notes=?
           WHERE id=?""",
        (name, role, phone, email, address, notes, contact_id),
    )
    conn.commit()
    conn.close()


def deactivate_contact(contact_id):
    """Soft-delete: keeps historical sales/stock records intact."""
    conn = get_connection()
    conn.execute("UPDATE contacts SET is_active=0 WHERE id=?", (contact_id,))
    conn.commit()
    conn.close()


def get_contacts(role_filter=None, search_text="", active_only=True):
    conn = get_connection()
    query = "SELECT * FROM contacts WHERE 1=1"
    params = []

    if active_only:
        query += " AND is_active=1"
    if role_filter and role_filter != "All":
        query += " AND (role=? OR role='Both')"
        params.append(role_filter)
    if search_text:
        query += " AND (name LIKE ? OR phone LIKE ? OR email LIKE ?)"
        like = f"%{search_text}%"
        params.extend([like, like, like])

    query += " ORDER BY name COLLATE NOCASE"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_contact_by_id(contact_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM contacts WHERE id=?", (contact_id,)).fetchone()
    conn.close()
    return row


# ---------------------------------------------------------------------
# CATEGORIES
# ---------------------------------------------------------------------

def add_category(name):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO categories (name) VALUES (?)", (name,))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # duplicate name
    finally:
        conn.close()


def update_category(category_id, name):
    conn = get_connection()
    try:
        conn.execute("UPDATE categories SET name=? WHERE id=?", (name, category_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def delete_category(category_id):
    conn = get_connection()
    conn.execute("DELETE FROM categories WHERE id=?", (category_id,))
    conn.commit()
    conn.close()


def get_categories():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM categories ORDER BY name COLLATE NOCASE").fetchall()
    conn.close()
    return rows


# ---------------------------------------------------------------------
# STOCK
# ---------------------------------------------------------------------

def add_stock(category_id, investor_id, particular, gross_weight, pd_weight,
              diamond, solitaire, colour_stone, date_added, remarks):
    conn = get_connection()
    conn.execute(
        """INSERT INTO stock
           (category_id, investor_id, particular, gross_weight, pd_weight,
            diamond, solitaire, colour_stone, date_added, remarks, status)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'In Stock')""",
        (category_id, investor_id, particular, gross_weight, pd_weight,
         diamond, solitaire, colour_stone, date_added, remarks),
    )
    conn.commit()
    conn.close()


def update_stock(stock_id, category_id, investor_id, particular, gross_weight,
                  pd_weight, diamond, solitaire, colour_stone, date_added, remarks):
    conn = get_connection()
    conn.execute(
        """UPDATE stock SET category_id=?, investor_id=?, particular=?, gross_weight=?,
           pd_weight=?, diamond=?, solitaire=?, colour_stone=?, date_added=?, remarks=?
           WHERE id=?""",
        (category_id, investor_id, particular, gross_weight, pd_weight,
         diamond, solitaire, colour_stone, date_added, remarks, stock_id),
    )
    conn.commit()
    conn.close()


def delete_stock(stock_id):
    conn = get_connection()
    conn.execute("DELETE FROM stock WHERE id=?", (stock_id,))
    conn.commit()
    conn.close()


def get_stock(category_id=None, investor_id=None, date_from=None, date_to=None,
              status=None, search_text=""):
    conn = get_connection()
    query = """
        SELECT stock.*, categories.name AS category_name, contacts.name AS investor_name
        FROM stock
        LEFT JOIN categories ON stock.category_id = categories.id
        LEFT JOIN contacts ON stock.investor_id = contacts.id
        WHERE 1=1
    """
    params = []

    if category_id:
        query += " AND stock.category_id=?"
        params.append(category_id)
    if investor_id:
        query += " AND stock.investor_id=?"
        params.append(investor_id)
    if date_from:
        query += " AND stock.date_added >= ?"
        params.append(date_from)
    if date_to:
        query += " AND stock.date_added <= ?"
        params.append(date_to)
    if status and status != "All":
        query += " AND stock.status=?"
        params.append(status)
    if search_text:
        query += " AND (stock.particular LIKE ? OR stock.remarks LIKE ?)"
        like = f"%{search_text}%"
        params.extend([like, like])

    query += " ORDER BY stock.date_added DESC, stock.id DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_stock_by_id(stock_id):
    conn = get_connection()
    row = conn.execute(
        """SELECT stock.*, categories.name AS category_name, contacts.name AS investor_name
           FROM stock
           LEFT JOIN categories ON stock.category_id = categories.id
           LEFT JOIN contacts ON stock.investor_id = contacts.id
           WHERE stock.id=?""",
        (stock_id,),
    ).fetchone()
    conn.close()
    return row


def get_available_stock_for_sale(search_text=""):
    """Only items not yet sold -- used to populate the sale screen's item picker."""
    conn = get_connection()
    query = """
        SELECT stock.*, categories.name AS category_name
        FROM stock
        LEFT JOIN categories ON stock.category_id = categories.id
        WHERE stock.status='In Stock'
    """
    params = []
    if search_text:
        query += " AND stock.particular LIKE ?"
        params.append(f"%{search_text}%")
    query += " ORDER BY stock.date_added DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def mark_stock_sold(stock_id):
    conn = get_connection()
    conn.execute("UPDATE stock SET status='Sold' WHERE id=?", (stock_id,))
    conn.commit()
    conn.close()


def mark_stock_unsold(stock_id):
    """Used when a sale is deleted -- returns item to available inventory."""
    conn = get_connection()
    conn.execute("UPDATE stock SET status='In Stock' WHERE id=?", (stock_id,))
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------
# SALES
# ---------------------------------------------------------------------

def add_sale(stock_id, customer_id, investor_id, sale_date, amount, remarks):
    conn = get_connection()
    conn.execute(
        """INSERT INTO sales (stock_id, customer_id, investor_id, sale_date, amount, remarks)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (stock_id, customer_id, investor_id, sale_date, amount, remarks),
    )
    conn.commit()
    conn.close()
    if stock_id:
        mark_stock_sold(stock_id)


def update_sale(sale_id, customer_id, investor_id, sale_date, amount, remarks):
    conn = get_connection()
    conn.execute(
        """UPDATE sales SET customer_id=?, investor_id=?, sale_date=?, amount=?, remarks=?
           WHERE id=?""",
        (customer_id, investor_id, sale_date, amount, remarks, sale_id),
    )
    conn.commit()
    conn.close()


def delete_sale(sale_id):
    conn = get_connection()
    row = conn.execute("SELECT stock_id FROM sales WHERE id=?", (sale_id,)).fetchone()
    conn.execute("DELETE FROM sales WHERE id=?", (sale_id,))
    conn.commit()
    conn.close()
    if row and row["stock_id"]:
        mark_stock_unsold(row["stock_id"])


def get_sales(customer_id=None, investor_id=None, date_from=None, date_to=None, search_text=""):
    conn = get_connection()
    query = """
        SELECT sales.*,
               stock.particular AS item_name,
               stock.category_id AS category_id,
               categories.name AS category_name,
               cust.name AS customer_name,
               inv.name AS investor_name
        FROM sales
        LEFT JOIN stock ON sales.stock_id = stock.id
        LEFT JOIN categories ON stock.category_id = categories.id
        LEFT JOIN contacts cust ON sales.customer_id = cust.id
        LEFT JOIN contacts inv ON sales.investor_id = inv.id
        WHERE 1=1
    """
    params = []

    if customer_id:
        query += " AND sales.customer_id=?"
        params.append(customer_id)
    if investor_id:
        query += " AND sales.investor_id=?"
        params.append(investor_id)
    if date_from:
        query += " AND sales.sale_date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND sales.sale_date <= ?"
        params.append(date_to)
    if search_text:
        query += " AND (stock.particular LIKE ? OR sales.remarks LIKE ? OR cust.name LIKE ?)"
        like = f"%{search_text}%"
        params.extend([like, like, like])

    query += " ORDER BY sales.sale_date DESC, sales.id DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_sale_by_id(sale_id):
    conn = get_connection()
    row = conn.execute(
        """SELECT sales.*, stock.particular AS item_name
           FROM sales LEFT JOIN stock ON sales.stock_id = stock.id
           WHERE sales.id=?""",
        (sale_id,),
    ).fetchone()
    conn.close()
    return row


# ---------------------------------------------------------------------
# REPORTS / DASHBOARD
# ---------------------------------------------------------------------

def get_dashboard_summary():
    """High-level counts and totals shown on the main dashboard."""
    conn = get_connection()
    summary = {}
    summary["total_stock_items"] = conn.execute(
        "SELECT COUNT(*) FROM stock WHERE status='In Stock'"
    ).fetchone()[0]
    summary["total_sold_items"] = conn.execute(
        "SELECT COUNT(*) FROM stock WHERE status='Sold'"
    ).fetchone()[0]
    summary["total_customers"] = conn.execute(
        "SELECT COUNT(*) FROM contacts WHERE is_active=1 AND (role='Customer' OR role='Both')"
    ).fetchone()[0]
    summary["total_investors"] = conn.execute(
        "SELECT COUNT(*) FROM contacts WHERE is_active=1 AND (role='Investor' OR role='Both')"
    ).fetchone()[0]
    summary["total_sales_amount"] = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM sales"
    ).fetchone()[0]
    summary["total_stock_weight"] = conn.execute(
        "SELECT COALESCE(SUM(gross_weight), 0) FROM stock WHERE status='In Stock'"
    ).fetchone()[0]
    conn.close()
    return summary


def get_sales_report(date_from=None, date_to=None):
    """All sales in a date range, used for the general sales report."""
    return get_sales(date_from=date_from, date_to=date_to)


def get_customer_report(date_from=None, date_to=None):
    """Sales grouped per customer -- total spent, item count, last purchase."""
    conn = get_connection()
    query = """
        SELECT cust.id, cust.name, cust.phone,
               COUNT(sales.id) AS total_purchases,
               COALESCE(SUM(sales.amount), 0) AS total_spent,
               MAX(sales.sale_date) AS last_purchase
        FROM contacts cust
        LEFT JOIN sales ON sales.customer_id = cust.id
        WHERE cust.role IN ('Customer', 'Both') AND cust.is_active=1
    """
    params = []
    conditions = []
    if date_from:
        conditions.append("(sales.sale_date >= ? OR sales.sale_date IS NULL)")
        params.append(date_from)
    if date_to:
        conditions.append("(sales.sale_date <= ? OR sales.sale_date IS NULL)")
        params.append(date_to)
    if conditions:
        query += " AND " + " AND ".join(conditions)
    query += " GROUP BY cust.id ORDER BY total_spent DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_investor_report(date_from=None, date_to=None):
    """Investment & sales activity grouped per investor."""
    conn = get_connection()
    query = """
        SELECT inv.id, inv.name, inv.phone,
               COUNT(DISTINCT stock.id) AS stock_items,
               COALESCE(SUM(DISTINCT_STOCK.gross_weight), 0) AS total_weight,
               COUNT(DISTINCT sales.id) AS items_sold,
               COALESCE(SUM(sales.amount), 0) AS total_sales_amount
        FROM contacts inv
        LEFT JOIN stock ON stock.investor_id = inv.id
        LEFT JOIN (SELECT id, gross_weight FROM stock) AS DISTINCT_STOCK ON DISTINCT_STOCK.id = stock.id
        LEFT JOIN sales ON sales.investor_id = inv.id
        WHERE inv.role IN ('Investor', 'Both') AND inv.is_active=1
        GROUP BY inv.id
        ORDER BY total_sales_amount DESC
    """
    rows = conn.execute(query).fetchall()
    conn.close()
    return rows


def get_category_report(date_from=None, date_to=None):
    """Stock and sales performance grouped per category."""
    conn = get_connection()
    query = """
        SELECT categories.id, categories.name,
               COUNT(DISTINCT stock.id) AS total_items,
               SUM(CASE WHEN stock.status='In Stock' THEN 1 ELSE 0 END) AS in_stock_count,
               SUM(CASE WHEN stock.status='Sold' THEN 1 ELSE 0 END) AS sold_count,
               COALESCE(SUM(stock.gross_weight), 0) AS total_weight
        FROM categories
        LEFT JOIN stock ON stock.category_id = categories.id
        GROUP BY categories.id
        ORDER BY categories.name COLLATE NOCASE
    """
    rows = conn.execute(query).fetchall()
    conn.close()
    return rows


def get_inventory_report(date_from=None, date_to=None):
    """Snapshot of current in-stock inventory (for the inventory report)."""
    return get_stock(status="In Stock")
