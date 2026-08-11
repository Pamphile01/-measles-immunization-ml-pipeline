from extract import main as run_extract
from load_raw import main as run_load_raw
from load_clean import load_raw_from_db, rebuild_clean_table
from clean import clean_data
from logger import get_logger

logger = get_logger(__name__)


def main():
    logger.info("=== Pipeline run started ===")

    try:
        logger.info("Step 1/3: Extract")
        run_extract()
    except Exception as e:
        logger.error(f"Pipeline FAILED at Extract step: {e}")
        raise

    try:
        logger.info("Step 2/3: Load raw")
        run_load_raw()
    except Exception as e:
        logger.error(f"Pipeline FAILED at Load Raw step: {e}")
        raise

    try:
        logger.info("Step 3/3: Load clean")
        df_raw = load_raw_from_db()
        df_clean = clean_data(df_raw)
        row_count = rebuild_clean_table(df_clean)
        logger.info(f"Load Clean step wrote {row_count} rows")
    except Exception as e:
        logger.error(f"Pipeline FAILED at Load Clean step: {e}")
        raise

    logger.info("=== Pipeline run completed successfully ===")


if __name__ == "__main__":
    main() 