"""
clean.py
Job: validate and clean the raw WHS4_100 data.
Filters to country-level rows only, drops rows with missing or
out-of-range values, removes duplicates, and reports exactly
what was dropped and why.
"""

import json
from pathlib import Path
import pandas as pd

from logger import get_logger

logger = get_logger(__name__)


def load_to_dataframe(raw_json):
    """
    Convert the raw WHO API JSON response into a pandas DataFrame.

    Args:
        raw_json: the parsed JSON dict from the API (has a "value" key
                   containing the list of records).

    Returns:
        A pandas DataFrame, one row per record.
    """
    records = raw_json["value"]
    df = pd.DataFrame(records)
    return df


def clean_data(df):
    """
    Validate and clean the raw WHS4_100 DataFrame.

    Steps:
        1. Keep only country-level rows (drop region/global/income-group rows)
        2. Drop rows with a missing NumericValue
        3. Drop rows where NumericValue is outside the valid 0-100 range
        4. Drop duplicate (country, year) pairs

    Args:
        df: raw DataFrame from load_to_dataframe()

    Returns:
        A cleaned DataFrame.
    """
    initial_count = len(df)

    # Step 1: keep only actual country rows
    df = df[df["SpatialDimType"] == "COUNTRY"].copy()
    after_country_filter = len(df)
    logger.info(f"Dropped {initial_count - after_country_filter} non-country rows "
                f"(regions/global/income-groups)")

    # Step 2: drop rows with no value at all
    before_null_drop = len(df)
    df = df.dropna(subset=["NumericValue"])
    dropped_nulls = before_null_drop - len(df)
    if dropped_nulls > 0:
        logger.warning(f"Dropped {dropped_nulls} rows with missing NumericValue")
    else:
        logger.info(f"Dropped {dropped_nulls} rows with missing NumericValue")

    # Step 3: drop rows with an impossible percentage
    before_range_filter = len(df)
    df = df[(df["NumericValue"] >= 0) & (df["NumericValue"] <= 100)]
    dropped_range = before_range_filter - len(df)
    if dropped_range > 0:
        logger.warning(f"Dropped {dropped_range} rows with NumericValue outside the 0-100 range")
    else:
        logger.info(f"Dropped {dropped_range} rows with NumericValue outside the 0-100 range")

    # Step 4: drop duplicate country+year rows, keep the first
    before_dedupe = len(df)
    df = df.drop_duplicates(subset=["SpatialDim", "TimeDim"])
    logger.info(f"Dropped {before_dedupe - len(df)} duplicate (country, year) rows")

    logger.info(f"Final clean row count: {len(df)} (started with {initial_count})")
    return df


if __name__ == "__main__":
    raw_files = sorted(Path("data/raw").glob("whs4_100_*.json"))

    if not raw_files:
        raise FileNotFoundError(
            "No raw JSON files found in data/raw/. Run extract.py first."
        )

    latest_file = raw_files[-1]
    logger.info(f"Loading {latest_file}")

    with open(latest_file, "r", encoding="utf-8") as f:
        raw_json = json.load(f)

    df = load_to_dataframe(raw_json)
    logger.info(f"Loaded {len(df)} raw records")

    df = clean_data(df)

    print("\nFirst 5 rows:")
    print(df.head())

    print("\nColumn data types:")
    print(df.dtypes)