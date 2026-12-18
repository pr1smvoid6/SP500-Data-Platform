import pandas as pd
import json

# Using Logging Instead of Print Statements
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Main Function for Standardization
def standardize_market_data():

    try:
        # Load cleaned dataset
        df = pd.read_csv("data/processed/sp500_cleaned.csv")

        # Convert date into standard UTC timestamp
        df["date"] = pd.to_datetime(df["date"], utc=True)

        # Rename date to event_time
        df = df.rename(columns={"date": "event_time"})

        # Generate a unique ID for each stock-date record
        df["event_id"] = (df["ticker"] + "_" + df["event_time"].dt.strftime("%Y-%m-%d"))

        # Add schema version
        df["schema_version"] = "1.0"

        # Save standardized records as JSON Lines
        # What is JSON Lines (.jsonl)?
        # Unlike a normal JSON file containing one large array, JSON Lines stores each record as a separate JSON object on its own line.
        # That's convenient for streaming because each line can later be treated as an individual Kafka event.
        df.to_json(
            "data/processed/sp500_standardized.jsonl",
            orient="records",
            lines=True,
            date_format="iso"
        )

        logging.info("Standardized dataset saved successfully.")
        logging.info(f"Total standardized records: {len(df)}")

        # Read the first event from the JSONL file - Testing Jsonl file saved successfully or not.
        with open(
            "data/processed/sp500_standardized.jsonl",
            "r"
        ) as file:
            first_event = json.loads(file.readline())

        logging.info("Sample standardized event: %s", first_event)

    except FileNotFoundError:
        logging.exception("Required dataset file not found.")
        raise

    except Exception:
        logging.exception("An unexpected error occurred during standardization.")
        raise


if __name__ == "__main__":
    standardize_market_data()