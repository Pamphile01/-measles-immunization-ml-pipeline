"""
db.py
Job: provide a single, reusable way to open a connection to the
PostgreSQL database, using credentials loaded from the .env file.
No password or connection detail is ever hardcoded here.
"""

import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """
    Open and return a new connection to the PostgreSQL database,
    using credentials loaded from the .env file.

    Returns:
        A psycopg2 connection object.

    Raises:
        psycopg2.OperationalError if the connection fails
        (wrong password, server not running, wrong host/port, etc.)
    """
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )
    return conn


if __name__ == "__main__":
    conn = get_connection()
    print("Connected successfully!")
    print(conn)
    conn.close()