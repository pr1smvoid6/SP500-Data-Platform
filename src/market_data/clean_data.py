import pandas as pd
import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def clean_market_data():

    try:

        # Load original dataset
        df = pd.read_csv(BASE_DIR / "data/raw/sp500_stock_prices.csv")

        # Convert date column into datetime format
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

        # Identify invalid OHLC records
        invalid_ohlc = (
            (df["high"] < df["low"]) |
            (df["high"] < df["open"]) |
            (df["high"] < df["close"]) |
            (df["low"] > df["open"]) |
            (df["low"] > df["close"])
        )

        # Identify other invalid records
        invalid_records = (
            (df["open"] <= 0) |
            (df["high"] <= 0) |
            (df["low"] <= 0) |
            (df["close"] <= 0) |
            (df["adj_close"] <= 0) |
            (df["volume"] < 0) |
            df["date"].isna()
        )

        # Combine all invalid records
        invalid_indices = invalid_ohlc | invalid_records

        # Separate valid and invalid records
        clean_df = df[~invalid_indices].copy()
        quarantine_df = df[invalid_indices].copy()

        logging.info(f"Original records: {len(df)}")
        logging.info(f"Clean records: {len(clean_df)}")
        logging.info(f"Quarantined records: {len(quarantine_df)}")

        # Save cleaned dataset
        clean_df.to_csv(
            BASE_DIR / "data/processed/sp500_cleaned.csv",
            index=False
        )

        # Save quarantined records
        quarantine_df.to_csv(
            BASE_DIR / "data/processed/sp500_quarantine.csv",
            index=False
        )

        logging.info("Cleaned dataset saved successfully.")
        logging.info("Quarantined dataset saved successfully.")

    except FileNotFoundError:
        logging.exception("Raw dataset file not found.")
        raise

    except Exception:
        logging.exception("An unexpected error occurred.")
        raise


if __name__ == "__main__":
    clean_market_data()