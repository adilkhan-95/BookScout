
import sqlite3
import os
from pathlib import Path


# Store the database in the user's local application data folder.
APP_DATA_FOLDER = Path(
    os.environ.get("LOCALAPPDATA", str(Path.home()))
) / "BookScout"

DATABASE_FILE = APP_DATA_FOLDER / "books.db"


def initialize_database():
    """Create the application folder and favourites table."""

    try:
        APP_DATA_FOLDER.mkdir(parents=True, exist_ok=True)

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

    except sqlite3.Error as error:
        raise RuntimeError(
            f"Could not initialize the database: {error}"
        )


def add_favourite(title, author="", source="", details=""):
    """Save a book to the favourites database."""

    try:
        with sqlite3.connect(DATABASE_FILE) as connection:
            connection.execute("""
                INSERT OR IGNORE INTO favourites
                (title, author, source, details)
                VALUES (?, ?, ?, ?)
            """, (title, author, source, details))

    except sqlite3.Error as error:
        raise RuntimeError(f"Could not save favourite: {error}")


def get_favourites():
    """Return all saved favourite books."""

    try:
        with sqlite3.connect(DATABASE_FILE) as connection:
            cursor = connection.execute("""
                SELECT title, author, source, details
                FROM favourites
                ORDER BY title
            """)

            return cursor.fetchall()

    except sqlite3.Error as error:
        raise RuntimeError(f"Could not load favourites: {error}")
