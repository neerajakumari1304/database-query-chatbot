"""
sql_executor.py
Executes validated SQL against PostgreSQL or a SQLite fallback and returns a pandas DataFrame.
"""
from typing import Tuple
import os
import pandas as pd
from pathlib import Path
from src.db_config import create_database_engine, get_database_url


def execute_sql(sql: str, db_path: str = "database/sample.db") -> Tuple[pd.DataFrame, str]:
    """
    Execute SQL against the configured database.

    If `DATABASE_URL` env var is set, use SQLAlchemy to connect (Postgres). Otherwise,
    fall back to SQLite file path provided by `db_path`.

    Returns (DataFrame, message). DataFrame may be empty on error.
    """
    try:
        database_url = get_database_url()
        if database_url:
            # Use SQLAlchemy engine for Postgres or other SQL backends
            from sqlalchemy import text

            engine = create_database_engine()
            with engine.connect() as conn:
                df = pd.read_sql_query(text(sql), con=conn)
            return df, "OK"
        else:
            # SQLite fallback
            import sqlite3

            db_file = Path(db_path)
            if not db_file.exists():
                db_file = Path(__file__).parent.parent / db_path

            conn = sqlite3.connect(str(db_file))
            df = pd.read_sql_query(sql, conn)
            conn.close()
            return df, "OK"
    except Exception as e:
        return pd.DataFrame(), f"Execution error: {e}"
