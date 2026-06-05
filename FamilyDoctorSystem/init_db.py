import sqlite3
import os

# Path for database file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database.db')


def init_db():
    """
    Initialize the SQLite database and create the `appointments` table.

    Why: Ensures the database and schema exist before running the application.
    How: Connects to SQLite and executes a CREATE TABLE statement if the table does not exist.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create the appointments table with specified fields
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT NOT NULL,
        phone TEXT NOT NULL,
        health_card TEXT NOT NULL,
        appointment_date TEXT NOT NULL,
        appointment_time TEXT NOT NULL,
        reason TEXT
    )
    ''')

    # Commit changes and close connection
    conn.commit()
    conn.close()


if __name__ == '__main__':
    print('Initializing database at:', DB_PATH)
    init_db()
    print('Database initialized successfully.')
