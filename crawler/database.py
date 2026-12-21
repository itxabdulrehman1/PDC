import sqlite3

DATABASE_NAME = "data/crawler_results.db"

def create_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    return conn

def create_table(conn):
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS crawled_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT NOT NULL,
            status INTEGER,
            size INTEGER,
            title TEXT
        )
    ''')
    conn.commit()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS performance_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mode TEXT NOT NULL,
            duration REAL NOT NULL,
            urls_crawled INTEGER NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()

def insert_crawled_data(conn, data):
    cursor = conn.cursor()
    cursor.executemany("INSERT INTO crawled_data (url, status, size, title) VALUES (?, ?, ?, ?)", data)
    conn.commit()

def insert_performance_data(conn, mode, duration, urls_crawled):
    cursor = conn.cursor()
    cursor.execute("INSERT INTO performance_metrics (mode, duration, urls_crawled) VALUES (?, ?, ?)",
                   (mode, duration, urls_crawled))
    conn.commit()

def get_latest_performance_data(mode):
    conn = None
    try:
        conn = sqlite3.connect(DATABASE_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT duration FROM performance_metrics WHERE mode = ? ORDER BY timestamp DESC LIMIT 1", (mode,))
        result = cursor.fetchone()
        return result[0] if result else None
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return None
    finally:
        if conn:
            conn.close()
