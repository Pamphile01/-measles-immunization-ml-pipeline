"""
load_raw.py
Job: read the most recent raw WHO API JSON file from data/raw/
and insert its records into the raw_measles_data PostgreSQL table.
Safe to re-run: existing rows (matched by id) are skipped via
ON CONFLICT DO NOTHING, never duplicated.
"""

import json
import psycopg2.extras
from pathlib import Path
from db import get_connection
from logger import get_logger
from extract import fetch_indicator_data, save_raw_json

logger = get_logger(__name__)


def load_raw_json_to_db(json_path):
    """
    Read a raw WHO API JSON file from disk and insert its records
    into the raw_measles_data table. Safe to re-run: existing rows
    (matched by id) are skipped, never duplicated.

    Args:
        json_path: path to the .json file saved by extract.py

    Returns:
        The number of rows actually inserted (new rows only).
    """
    logger.info(f"Loading raw JSON from {json_path}")

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = data["value"]
    logger.info(f"Read {len(records)} records from file")

    rows = []
    for r in records:
        rows.append((
            r.get("Id"),
            r.get("IndicatorCode"),
            r.get("SpatialDimType"),
            r.get("SpatialDim"),
            r.get("ParentLocationCode"),
            r.get("ParentLocation"),
            r.get("TimeDim"),
            r.get("Value"),
            r.get("NumericValue"),
            r.get("Low"),
            r.get("High"),
            r.get("Date"),
        ))

    insert_sql = """
        INSERT INTO raw_measles_data (
            id, indicator_code, spatial_dim_type, spatial_dim,
            parent_location_code, parent_location, time_dim,
            value, numeric_value, low, high, date
        )
        VALUES %s
        ON CONFLICT (id) DO NOTHING
    """

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            # execute_values batches internally (default page size 100),
            # so cur.rowcount only reflects the LAST batch, not the total.
            # Measuring before/after table size gives the true count.
            cur.execute("SELECT COUNT(*) FROM raw_measles_data")
            before_count = cur.fetchone()[0]

            psycopg2.extras.execute_values(cur, insert_sql, rows)

            cur.execute("SELECT COUNT(*) FROM raw_measles_data")
            after_count = cur.fetchone()[0]

        conn.commit()
        inserted_count = after_count - before_count
        logger.info(f"Inserted {inserted_count} new rows (duplicates skipped)")
        return inserted_count
    except Exception as e:
        conn.rollback()
        logger.error(f"Insert failed, rolled back: {e}")
        raise
    finally:
        conn.close()


def main():
    raw_dir = Path("data/raw")
    latest_file = max(raw_dir.glob("*.json"), key=lambda p: p.stat().st_mtime)
    logger.info(f"Using most recent raw file: {latest_file}")

    inserted = load_raw_json_to_db(latest_file)
    print(f"Done. {inserted} new rows inserted.")
    return inserted


if __name__ == "__main__":
    main()