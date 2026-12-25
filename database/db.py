import sqlite3
from flask import g
from werkzeug.security import generate_password_hash
from datetime import datetime, date

DATABASE = 'spendly.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
    return db

def init_db():
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            description TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')

    db.commit()
    db.close()

def seed_db():
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")

    cursor.execute('SELECT COUNT(*) FROM users')
    count = cursor.fetchone()[0]

    if count > 0:
        db.close()
        return

    # Demo User
    demo_password_hash = generate_password_hash("demo123")
    cursor.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        ("Demo User", "demo@spendly.com", demo_password_hash)
    )
    user_id = cursor.lastrowid

    # Get current year and month for realistic dates spread across current month
    today = date.today()
    year_month = today.strftime("%Y-%m")

    sample_expenses = [
        (user_id, 450.00, "Food", f"{year_month}-02", "Grocery shopping at D-Mart"),
        (user_id, 120.00, "Transport", f"{year_month}-05", "Uber trip to office"),
        (user_id, 2500.00, "Bills", f"{year_month}-08", "Electricity bill"),
        (user_id, 800.00, "Health", f"{year_month}-12", "Pharmacy medicine purchase"),
        (user_id, 1500.00, "Entertainment", f"{year_month}-15", "Movie tickets & dinner"),
        (user_id, 3200.00, "Shopping", f"{year_month}-18", "New running shoes"),
        (user_id, 350.00, "Other", f"{year_month}-21", "Stationery and notebooks"),
        (user_id, 650.00, "Food", f"{year_month}-24", "Weekend dinner with friends"),
    ]

    cursor.executemany(
        """
        INSERT INTO expenses (user_id, amount, category, date, description)
        VALUES (?, ?, ?, ?, ?)
        """,
        sample_expenses
    )

    db.commit()
    db.close()
