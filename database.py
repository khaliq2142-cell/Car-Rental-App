import sqlite3
import os
import hashlib
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────
# DATABASE CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "car_rental.db")
BUSINESS_NAME = "Al Abbas Rent A Car"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def initialize_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Base Tables (If they don't exist)
    cursor.execute('''CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, cnic TEXT UNIQUE NOT NULL,
        phone TEXT UNIQUE NOT NULL, address TEXT, license_number TEXT, cnic_image_path TEXT, rating TEXT DEFAULT 'Normal'
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS cars (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, model TEXT NOT NULL,
        number_plate TEXT UNIQUE NOT NULL, rent_per_day REAL NOT NULL, status TEXT DEFAULT 'Available'
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS rentals (
        id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER NOT NULL, car_id INTEGER NOT NULL,
        start_date TEXT NOT NULL, end_date TEXT NOT NULL, total_days INTEGER NOT NULL,
        total_rent REAL NOT NULL, advance_payment REAL NOT NULL, remaining_amount REAL NOT NULL,
        payment_status TEXT DEFAULT 'Partial', actual_return_date TEXT, late_days INTEGER DEFAULT 0,
        late_fee REAL DEFAULT 0.0, damage_charges REAL DEFAULT 0.0, final_amount REAL,
        condition_before TEXT, condition_after TEXT, FOREIGN KEY(customer_id) REFERENCES customers(id), FOREIGN KEY(car_id) REFERENCES cars(id)
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS rental_documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT, rental_id INTEGER NOT NULL, type TEXT,
        file_path TEXT NOT NULL, date TEXT NOT NULL, FOREIGN KEY(rental_id) REFERENCES rentals(id)
    )''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS maintenance (
        id INTEGER PRIMARY KEY AUTOINCREMENT, car_id INTEGER NOT NULL, service_type TEXT,
        last_service_date TEXT NOT NULL, next_due TEXT NOT NULL, cost REAL DEFAULT 0.0, notes TEXT,
        FOREIGN KEY(car_id) REFERENCES cars(id)
    )''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS payment_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT, rental_id INTEGER NOT NULL, date TEXT NOT NULL,
        amount REAL NOT NULL, remaining REAL NOT NULL, FOREIGN KEY(rental_id) REFERENCES rentals(id)
    )''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT,
        amount REAL NOT NULL, date TEXT NOT NULL, car_id INTEGER, category TEXT DEFAULT 'Other',
        FOREIGN KEY(car_id) REFERENCES cars(id)
    )''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL,
        role TEXT NOT NULL, must_change_password INTEGER DEFAULT 0
    )''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS activity_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, action TEXT NOT NULL,
        timestamp TEXT NOT NULL, FOREIGN KEY(user_id) REFERENCES users(id)
    )''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT UNIQUE NOT NULL, value TEXT NOT NULL
    )''')

    _run_migrations(cursor)
    conn.commit()
    conn.close()

def _run_migrations(cursor):
    # Proactive Table Info Check for Maintenance
    cursor.execute("PRAGMA table_info(maintenance)")
    m_cols = [c[1] for c in cursor.fetchall()]
    if 'service_type' not in m_cols: cursor.execute("ALTER TABLE maintenance ADD COLUMN service_type TEXT")
    if 'cost' not in m_cols: cursor.execute("ALTER TABLE maintenance ADD COLUMN cost REAL DEFAULT 0.0")

    # Rentals Table Migrations
    cursor.execute("PRAGMA table_info(rentals)")
    r_cols = [c[1] for c in cursor.fetchall()]
    for col in ['actual_return_date', 'late_days', 'late_fee', 'damage_charges', 'final_amount', 'condition_before', 'condition_after']:
        if col not in r_cols: cursor.execute(f"ALTER TABLE rentals ADD COLUMN {col} TEXT")

    # Rental Documents Migrations (Fix for the reported error)
    cursor.execute("PRAGMA table_info(rental_documents)")
    doc_cols = [c[1] for c in cursor.fetchall()]
    if 'type' not in doc_cols: cursor.execute("ALTER TABLE rental_documents ADD COLUMN type TEXT")
    if 'date' not in doc_cols: cursor.execute("ALTER TABLE rental_documents ADD COLUMN date TEXT")

    # Customers Table Migrations
    cursor.execute("PRAGMA table_info(customers)")
    c_cols = [c[1] for c in cursor.fetchall()]
    if 'city' not in c_cols: cursor.execute("ALTER TABLE customers ADD COLUMN city TEXT")
    if 'reference' not in c_cols: cursor.execute("ALTER TABLE customers ADD COLUMN reference TEXT")
    if 'tags' not in c_cols: cursor.execute("ALTER TABLE customers ADD COLUMN tags TEXT")
    if 'notes' not in c_cols: cursor.execute("ALTER TABLE customers ADD COLUMN notes TEXT")

    # Seed Admin User
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        h = hashlib.sha256('admin'.encode('utf-8')).hexdigest()
        cursor.execute("INSERT INTO users (username, password_hash, role, must_change_password) VALUES (?,?,?,?)", ('admin', h, 'Admin', 1))

    # Seed Default Settings
    cursor.execute("SELECT COUNT(*) FROM settings")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO settings (key, value) VALUES ('business_name', ?)", (BUSINESS_NAME,))
        cursor.execute("INSERT INTO settings (key, value) VALUES ('whatsapp_notifications_enabled', 'True')")

def execute_query(query, params=(), commit=False):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute(query, params)
        if commit:
            conn.commit()
            return c.lastrowid
        return c.fetchall()
    finally: conn.close()

def get_setting(key, default=""):
    r = execute_query("SELECT value FROM settings WHERE key=?", (key,))
    return r[0][0] if r else default

def get_all_customers(): return execute_query("SELECT * FROM customers ORDER BY name")
def get_all_cars(): return execute_query("SELECT * FROM cars ORDER BY name")
def get_available_cars(): return execute_query("SELECT * FROM cars WHERE status='Available' ORDER BY name")
def get_all_rentals():
    return execute_query("""
        SELECT r.id, c.name, cr.name, cr.number_plate, r.start_date, r.end_date, r.total_days,
               r.total_rent, r.advance_payment, r.remaining_amount, r.payment_status, r.actual_return_date
        FROM rentals r JOIN customers c ON r.customer_id = c.id JOIN cars cr ON r.car_id = cr.id ORDER BY r.id DESC
    """)
