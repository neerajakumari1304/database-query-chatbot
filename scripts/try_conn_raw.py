import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

try:
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        dbname=os.getenv("DB_NAME"),
    )
    cur = conn.cursor()
    cur.execute('SELECT 1')
    print('Connected, got:', cur.fetchone())
    cur.close()
    conn.close()
except Exception as e:
    print('Error:', type(e).__name__, e)
    raise
