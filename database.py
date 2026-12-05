
import sqlite3
from datetime import datetime

DATABASE_NAME = "passwordguard.db"


def create_table():
    """Create the analysis history table if it doesn't exist."""
    connection = sqlite3.connect(DATABASE_NAME)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                score INTEGER NOT NULL,
                strength TEXT NOT NULL,
                checks_passed INTEGER NOT NULL,
                total_checks INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_analysis(score, strength, checks_passed, total_checks):
    """Save analysis results without storing the actual password."""
    connection = sqlite3.connect(DATABASE_NAME)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO analysis_history
            (score, strength, checks_passed, total_checks, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            score,
            strength,
            checks_passed,
            total_checks,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        connection.commit()

    finally:
        connection.close()


def get_analysis_history():
    """Retrieve previous analysis results."""
    connection = sqlite3.connect(DATABASE_NAME)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, score, strength, checks_passed,
                   total_checks, created_at
            FROM analysis_history
            ORDER BY id DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()
