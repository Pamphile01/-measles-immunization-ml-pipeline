"""
extract.py
Job: pull WHS4_100 (measles immunization coverage) data from the
WHO GHO API, with retry logic on failure, and save the raw
response to data/raw/ as a timestamped JSON file.
"""

import requests
import time
import json
from pathlib import Path
from datetime import datetime

from logger import get_logger

logger = get_logger(__name__)


def fetch_indicator_data(indicator_code, max_retries=3, delay_seconds=5):
    """
    Fetch all records for a given WHO indicator code from the GHO API.

    Args:
        indicator_code: WHO indicator code, e.g. "WHS4_100"
        max_retries: how many times to try before giving up
        delay_seconds: how long to wait between retries

    Returns:
        The parsed JSON response (a dict) from the API.

    Raises:
        requests.exceptions.RequestException if all attempts fail.
    """
    url = f"https://ghoapi.azureedge.net/api/{indicator_code}"

    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Requesting {url} (attempt {attempt}/{max_retries})")
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()
            logger.info(f"Attempt {attempt} succeeded - {len(data['value'])} rows received")
            return data
        except requests.exceptions.RequestException as e:
            logger.warning(f"Attempt {attempt} failed: {e}")
            if attempt < max_retries:
                logger.info(f"Waiting {delay_seconds} seconds before retrying...")
                time.sleep(delay_seconds)
            else:
                logger.error("All retry attempts exhausted. Giving up.")
                raise


def save_raw_json(data, indicator_code, output_dir="data/raw"):
    """
    Save the raw API response to disk as a timestamped JSON file.

    Args:
        data: the parsed JSON (dict) to save
        indicator_code: used in the filename, e.g. "WHS4_100"
        output_dir: folder to save into (created if it doesn't exist)

    Returns:
        The Path object of the file that was written.
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    filename = f"{indicator_code.lower()}_{timestamp}.json"
    filepath = output_path / filename

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    logger.info(f"Saved raw response to {filepath}")
    return filepath


def main():
    indicator_code = "WHS4_100"

    logger.info(f"Starting extract for indicator {indicator_code}")
    data = fetch_indicator_data(indicator_code)
    save_raw_json(data, indicator_code)
    logger.info("Extraction completed successfully")


if __name__ == "__main__":
    main() 