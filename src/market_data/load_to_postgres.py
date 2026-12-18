import os
import json
import psycopg
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Database connection
conn = psycopg.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

# Path to standardized JSONL file
file_path = "SP500_Data_Platform/data/processed/sp500_standardized.jsonl"

# SQL COPY command
copy_query = """
COPY stock_prices (
    event_id,
    ticker,
    event_time,
    open,
    high,
    low,
    close,
    adj_close,
    volume,
    schema_version
)
FROM STDIN
"""

try:
    with conn.cursor() as cur:
        with cur.copy(copy_query) as copy:
            with open(file_path, "r", encoding="utf-8") as file:
                for line in file:
                    record = json.loads(line)

                    copy.write_row((
                        record["event_id"],
                        record["ticker"],
                        record["event_time"],
                        record["open"],
                        record["high"],
                        record["low"],
                        record["close"],
                        record["adj_close"],
                        record["volume"],
                        record["schema_version"]
                    ))

    conn.commit()
    print("Data loaded successfully!")

except Exception as e:
    conn.rollback()
    print("Error loading data:", e)

finally:
    conn.close()

