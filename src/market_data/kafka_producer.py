import json
import time
from kafka import KafkaProducer


# Connect to Kafka Broker
producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8")
)


# Location of our Standardized Raw Data
file_path = "SP500_Data_Platform/data/processed/sp500_raw_standardized.jsonl"


# Read records and publish them
try:
    with open(file_path, "r", encoding="utf-8") as file:

        for count, line in enumerate(file, start=1):
            record = json.loads(line)
            producer.send("market.raw", value=record)

            # Report progress after every 10,000 records
            if count % 10000 == 0:
                producer.flush()
                print(f"Published {count} records")

    producer.flush()
    print(f"\nFinished! Total records published: {count}")

except Exception as error:
    print("Error:", error)

finally:
    producer.close()
