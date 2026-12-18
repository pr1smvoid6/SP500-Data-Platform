import json
import os
import time

import psycopg
from dotenv import load_dotenv
from kafka import KafkaConsumer
from kafka import KafkaProducer

# Load database credentials
load_dotenv()

# Connect to PostgreSQL
def create_db_connection():
	return psycopg.connect(
	    host=os.getenv("DB_HOST"),
	    port=os.getenv("DB_PORT"),
	    dbname=os.getenv("DB_NAME"),
	    user=os.getenv("DB_USER"),
	    password=os.getenv("DB_PASSWORD")
	)
	
conn = create_db_connection()

# Restart PostgreSQL Connection Function
def reconnect_db():
    global conn

    while True:
        print("Reconnecting to PostgreSQL...")

        try:
            try:
                conn.close()
            except Exception:
                pass

            conn = create_db_connection()

            print("PostgreSQL reconnected successfully!")
            return

        except psycopg.OperationalError:
            print("PostgreSQL is still unavailable. Retrying in 5 seconds...")
            time.sleep(5)


# Connect to Kafka Consumer
def deserialize_message(value):
    if value is None:
        raise ValueError("Received an empty Kafka message")
    return json.loads(value.decode("utf-8"))

consumer = KafkaConsumer(
    "market.validated",
    bootstrap_servers="localhost:9092",
    value_deserializer=deserialize_message,
    group_id="postgres-10",
    auto_offset_reset="earliest",
    enable_auto_commit=False
)
print("Waiting for validated market data...\n")


# Creating a Kafka Producer & Quarintine Function - Send Invalid Data back to Quarantine Topic.
quarantine_producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8")
)

def send_to_quarantine(record, reason):
    record["rejection_reason"] = str(reason)

    quarantine_producer.send(
        "market.quarantine",
        value=record
    )

    quarantine_producer.flush()
    print(f"QUARANTINED: {record.get('ticker', 'UNKNOWN')} | {reason}")


# Storing Data in Postgres
try:
    for message in consumer:
        record = message.value   
        inserted = 0
        quarantined = False

        while True:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO stock_prices (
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
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (event_id) DO NOTHING
                        """,
                        (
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
                        )
                    )
                    inserted = cur.rowcount

                conn.commit()
                break

            # In case of any Connection Failure
            except (psycopg.OperationalError, psycopg.InterfaceError) as error:
                print("Database connection failed:", error)
                reconnect_db()

            # In Case any Invalid Data get entered & Rejected by Postgre Insertion
            except (
                psycopg.DataError,
                psycopg.IntegrityError,
                KeyError,
                TypeError,
                ValueError
            ) as error:
                
                conn.rollback()
                print("Invalid database record:", error)
                send_to_quarantine(record, error)
                quarantined = True
                break

        consumer.commit()


        if quarantined:
            print("Record moved to quarantine.")

        elif inserted == 1:
            print(f"INSERTED: {record['ticker']}")

        else:
            print(f"SKIPPED (duplicate): {record['ticker']}")

finally:
    quarantine_producer.close()
    consumer.close()
    conn.close()
