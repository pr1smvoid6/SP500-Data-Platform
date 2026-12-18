import pandas as pd

# Read the original raw CSV
input_file = "SP500_Data_Platform/data/raw/sp500_stock_prices.csv"

output_file = "SP500_Data_Platform/data/processed/sp500_raw_standardized.jsonl"

df = pd.read_csv(input_file)

# Convert date into UTC event_time
df["event_time"] = pd.to_datetime(df["date"], utc=True)

# Create a unique event ID
df["event_id"] = (
    df["ticker"].astype(str)
    + "_"
    + df["event_time"].dt.strftime("%Y-%m-%d")
)

# Remove the original date column
df.drop(columns=["date"], inplace=True)

# Add schema version
df["schema_version"] = "1.0"

# Save all records in JSON Lines format
df.to_json(
    output_file,
    orient="records",
    lines=True,
    date_format="iso"
)

print("Raw data standardized successfully!")
print("Total records:", len(df))
print("Output file:", output_file)
