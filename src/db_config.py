"""
Database configuration helpers.
"""
import os
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.engine import URL


def get_database_url() -> Optional[str]:
    """
    Return a SQLAlchemy database URL from either DATABASE_URL or DB_* settings.
    """
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url

    required = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    if not all(os.getenv(key) for key in required):
        return None

    return URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME"),
    ).render_as_string(hide_password=False)


def get_database_label() -> str:
    """Return a safe display label for the configured database."""
    if os.getenv("DB_NAME"):
        return f"{os.getenv('DB_NAME')} on {os.getenv('DB_HOST', 'localhost')}"
    if os.getenv("DATABASE_URL"):
        return "PostgreSQL via DATABASE_URL"
    return "SQLite sample database"


def get_database_schema() -> Optional[str]:
    """Return the configured PostgreSQL schema, if any."""
    return os.getenv("DB_SCHEMA")


def create_database_engine():
    """Create a SQLAlchemy engine using the configured database and schema."""
    database_url = get_database_url()
    if not database_url:
        return None

    schema = get_database_schema()
    connect_args = {}
    if schema:
        connect_args["options"] = f"-csearch_path={schema},public"

    return create_engine(database_url, connect_args=connect_args)
