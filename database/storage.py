import sqlite3
from pathlib import Path

DATABASE_FILE = Path(__file__).resolve().parent / "books.db"


def initialize_database():
    """Create the favourites table if it does not exist."""

    with sqlite3.connect(DATABASE_FILE) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS favourites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT,
                source TEXT,
                details TEXT,
                UNIQUE(title, source)
            )
        """)


def add_favourite(title, author="", source="", details=""):
    """Save a book to the favourites database."""

    with sqlite3.connect(DATABASE_FILE) as connection:
        connection.execute("""
            INSERT OR IGNORE INTO favourites
            (title, author, source, details)
            VALUES (?, ?, ?, ?)
        """, (title, author, source, details))


def get_favourites():
    """Return all saved favourite books."""

    with sqlite3.connect(DATABASE_FILE) as connection:
        cursor = connection.execute("""
            SELECT title, author, source, details
            FROM favourites
            ORDER BY title
        """)
        return cursor.fetchall()
