"""Database connection helper.

Uses MySQL when the MYSQL_HOST environment variable is set, otherwise
falls back to a local SQLite file so the project runs with no setup.
"""
import os
import sqlite3

SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS tickets (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT NOT NULL,
    email         TEXT NOT NULL,
    title         TEXT NOT NULL,
    description   TEXT,
    priority      TEXT NOT NULL DEFAULT 'MEDIUM',
    status        TEXT NOT NULL DEFAULT 'OPEN',
    created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def get_connection(sqlite_path="tickets.db"):
    """Return (connection, placeholder) for the configured database."""
    if os.getenv("MYSQL_HOST"):
        import mysql.connector  # pip install mysql-connector-python

        conn = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST"),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database=os.getenv("MYSQL_DATABASE", "support_db"),
        )
        return conn, "%s"

    conn = sqlite3.connect(sqlite_path)
    conn.executescript(SQLITE_SCHEMA)
    return conn, "?"
