"""
load_clean.py
Job: read all rows from raw_measles_data, run them through the
same clean_data() validation logic from clean.py, and rebuild
clean_measles_data with the result. Safe to re-run: the clean
table is deterministically rebuilt from raw data every time.
"""

import pandas as pd
import psycopg2.extras

from db import get_connection
from clean import clean_data
from logger import get_logger

logger = get_logger(__name__)


CREATE_CLEAN_TABLE_SQL = """
    CREATE TABLE IF NOT EXISTS clean_measles_data (
        id INTEGER PRIMARY KEY,
        country_code TEXT NOT NULL,
        year INTEGER NOT NULL,
        coverage_percent NUMERIC NOT NULL,
        parent_location TEXT
    )
"""


def load_raw_from_db():
    """
    Read every row from raw_measles_data into a DataFrame, with
    columns renamed to match what clean_data() (from clean.py)
    expects - the same names the WHO API originally used.

    Returns:
        A pandas DataFrame ready to pass into clean_data().
    """
    conn = get_connection()
    try:
        df = pd.read_sql("SELECT * FROM raw_measles_data", conn)
        logger.info(f"Loaded {len(df)} rows from raw_measles_data")

        df = df.rename(columns={
            "id": "Id",
            "spatial_dim_type": "SpatialDimType",
            "spatial_dim": "SpatialDim",
            "time_dim": "TimeDim",
            "numeric_value": "NumericValue",
            "parent_location": "ParentLocation",
        })
        return df
    finally:
        conn.close()


def rebuild_clean_table(df_clean):
    """
    Create clean_measles_data if needed, wipe it, and reload it
    from the given cleaned DataFrame. Safe to re-run: clean data
    is always fully reproducible from raw data, so truncating is
    not a data-loss risk (unlike the raw table).

    Args:
        df_clean: the output of clean_data() - must contain
                   Id, SpatialDim, TimeDim, NumericValue, ParentLocation

    Returns:
        The number of rows written to clean_measles_data.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(CREATE_CLEAN_TABLE_SQL)
            cur.execute("TRUNCATE TABLE clean_measles_data")

            rows = list(df_clean[[
                "Id", "SpatialDim", "TimeDim", "NumericValue", "ParentLocation"
            ]].itertuples(index=False, name=None))

            psycopg2.extras.execute_values(
                cur,
                """INSERT INTO clean_measles_data
                   (id, country_code, year, coverage_percent, parent_location)
                   VALUES %s""",
                rows
            )
        conn.commit()
        logger.info(f"Rebuilt clean_measles_data with {len(rows)} rows")
        return len(rows)
    except Exception as e:
        conn.rollback()
        logger.error(f"Rebuild failed, rolled back: {e}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    df_raw = load_raw_from_db()
    df_clean = clean_data(df_raw)
    row_count = rebuild_clean_table(df_clean)
    print(f"Done. clean_measles_data now has {row_count} rows.")