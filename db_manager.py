import sqlite3
import datetime
import os
import getpass

DB_FILE = "audit_logs.db"

def init_db():
    """Initializes the audit database."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            user TEXT,
            operation TEXT,
            details TEXT
        )
    ''')
    conn.commit()
    conn.close()

def log_audit(operation, details):
    """Records an operation in the SQLite audit database."""
    try:
        if not os.path.exists(DB_FILE):
            init_db()
            
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        user = getpass.getuser()
        
        cursor.execute('''
            INSERT INTO audit_logs (timestamp, user, operation, details)
            VALUES (?, ?, ?, ?)
        ''', (timestamp, user, operation, details))
        
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"CRITICAL: AUDIT_LOG_FAILURE: {e}")

def get_audit_history():
    """Retrieves all audit logs."""
    if not os.path.exists(DB_FILE):
        return []
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM audit_logs ORDER BY id DESC')
    rows = cursor.fetchall()
    conn.close()
    return rows
