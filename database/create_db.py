"""
Create a sample `employees` table and seed it with example rows.

This script supports PostgreSQL via DB_* settings or falls back to a local SQLite
file at `database/sample.db` when PostgreSQL is not configured.

Usage: python create_db.py
"""
from pathlib import Path
import os
import sys
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.db_config import create_database_engine, get_database_schema, get_database_url

load_dotenv()

SAMPLE_ROWS = [
    ("Alice", "Engineering", 120000),
    ("Bob", "Engineering", 95000),
    ("Carol", "Sales", 80000),
    ("David", "Sales", 85000),
    ("Eve", "HR", 70000),
    ("Frank", "Marketing", 78000),
    ("Grace", "Engineering", 110000),
    ("Heidi", "Finance", 99000),
    ("Ivan", "Engineering", 105000),
    ("Judy", "Marketing", 73000),
]


def create_database(database_url: str = None, sqlite_path: str = "sample.db") -> None:
    """Create table and seed rows. If database_url is provided, use it (Postgres),
    otherwise use SQLite file in `database/`.
    """
    if database_url:
        # Use SQLAlchemy to connect to the provided DATABASE_URL
        from sqlalchemy import text

        engine = create_database_engine()
        with engine.begin() as conn:
            schema = get_database_schema()
            if schema:
                conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema}"'))

            conn.execute(
                text(
                    """
                CREATE TABLE IF NOT EXISTS employees (
                    id SERIAL PRIMARY KEY,
                    name TEXT,
                    department TEXT,
                    salary INTEGER
                )
                """
                )
            )

            # Check existing rows
            result = conn.execute(text("SELECT COUNT(*) FROM employees"))
            count = result.scalar() or 0
            if count == 0:
                for row in SAMPLE_ROWS:
                    conn.execute(
                        text("INSERT INTO employees (name, department, salary) VALUES (:n, :d, :s)"),
                        {"n": row[0], "d": row[1], "s": row[2]},
                    )
                print(f"Inserted {len(SAMPLE_ROWS)} sample records into Postgres database")
            else:
                print("Database already populated.")
    else:
        # Fallback to SQLite file in database/
        import sqlite3

        db_dir = Path(__file__).parent
        path = db_dir / sqlite_path
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(path)
        cur = conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY,
                name TEXT,
                department TEXT,
                salary INTEGER
            )
            """
        )

        cur.execute("SELECT COUNT(*) FROM employees")
        if cur.fetchone()[0] == 0:
            cur.executemany(
                "INSERT INTO employees (name, department, salary) VALUES (?, ?, ?)", SAMPLE_ROWS
            )
            conn.commit()
            print(f"Inserted {len(SAMPLE_ROWS)} sample records into {path}")
        else:
            print("SQLite database already populated.")

        conn.close()


if __name__ == "__main__":
    db_url = get_database_url()
    sqlite_path = os.getenv("DATABASE_PATH", "sample.db")
    create_database(database_url=db_url, sqlite_path=sqlite_path)
