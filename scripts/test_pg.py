"""
Quick PostgreSQL connection tester.
Loads credentials from .env and attempts to connect using both psycopg2 and SQLAlchemy.
Prints detailed errors to help diagnose authentication issues.
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.db_config import create_database_engine, get_database_schema, get_database_url

load_dotenv()

DATABASE_URL = get_database_url()
USER = os.getenv("DB_USER")
PASSWORD = os.getenv("DB_PASSWORD")
HOST = os.getenv("DB_HOST")
PORT = os.getenv("DB_PORT")
DBNAME = os.getenv("DB_NAME")

print("Database:", {"user": USER, "host": HOST, "port": PORT, "dbname": DBNAME})
print("Schema:", get_database_schema() or "default")

errors = []

if DATABASE_URL:
    try:
        from sqlalchemy import text

        print("Trying SQLAlchemy with DATABASE_URL...")
        engine = create_database_engine()
        with engine.connect() as conn:
            r = conn.execute(text("SELECT 1"))
            print("SQLAlchemy connected, test query returned:", r.scalar())
    except Exception as e:
        errors.append(("sqlalchemy", str(e)))

try:
    import psycopg2
    if all([HOST, PORT, DBNAME, USER, PASSWORD]):
        try:
            print("Trying psycopg2 with individual parameters...")
            options = f"-csearch_path={get_database_schema()},public" if get_database_schema() else None
            conn = psycopg2.connect(
                host=HOST,
                port=PORT,
                dbname=DBNAME,
                user=USER,
                password=PASSWORD,
                options=options,
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            print("psycopg2 connected, test query returned:", cur.fetchone())
            cur.close()
            conn.close()
        except Exception as e:
            errors.append(("psycopg2_parts", str(e)))

except Exception as e:
    errors.append(("psycopg2_import", str(e)))

if errors:
    print("Errors encountered:")
    for tag, err in errors:
        print(tag, "->", err)
    raise SystemExit(1)

print("All connection attempts completed.")
