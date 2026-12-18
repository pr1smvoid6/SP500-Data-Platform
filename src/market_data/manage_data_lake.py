import shutil
from pathlib import Path

# using logging instead of print statements.
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Source directories
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

# Data Lake directories
LAKE_DIR = BASE_DIR / "data" / "lake"

BRONZE_DIR = LAKE_DIR / "bronze"
SILVER_DIR = LAKE_DIR / "silver"
GOLD_DIR = LAKE_DIR / "gold"
QUARANTINE_DIR = LAKE_DIR / "quarantine"

# Function for Copying Files - Used for Copying files to Bronze - Silver & Quarantine
def copy_file(source, destination):
    if source.exists():
        try:
            shutil.copy2(source, destination)
            logging.info("Copied: %s", source.name)

        except Exception:
            logging.exception("Failed to copy: %s", source.name)
            raise

    else:
        logging.warning("File not found: %s", source)


# Function to Manage Data.
def manage_data_lake():
    
    try:
        logging.info("Starting Data Lake update.")

        # BRONZE: Original raw data
        copy_file(
            RAW_DIR / "sp500_stock_prices.csv",
            BRONZE_DIR
        )

        # SILVER: Cleaned and standardized data
        copy_file(
            PROCESSED_DIR / "sp500_cleaned.csv",
            SILVER_DIR
        )

        copy_file(
            PROCESSED_DIR / "sp500_standardized.jsonl",
            SILVER_DIR
        )

        # QUARANTINE: Invalid records
        copy_file(
            PROCESSED_DIR / "sp500_quarantine.csv",
            QUARANTINE_DIR
        )

        logging.info("Data Lake update completed successfully.")

    except Exception:
        logging.exception("Data Lake update failed.")
        raise

if __name__ == "__main__":
    manage_data_lake()
