import json
from kafka import KafkaConsumer
from kafka import KafkaProducer

# Actual Validation Logic Function
def validate_record(record):

    required_fields = [
        "event_id",
        "ticker",
        "event_time",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
        "schema_version"
    ]

    # Check required fields
    for field in required_fields:
        if field not in record:
            return False, f"Missing field: {field}"

    # Check positive prices
    prices = ["open", "high", "low", "close", "adj_close"]
    for price in prices:
        if record[price] <= 0:
            return False, f"Invalid price: {price}"

    # Check OHLC relationship
    if (
        record["high"] < record["low"]
        or record["high"] < record["open"]
        or record["high"] < record["close"]
        or record["low"] > record["open"]
        or record["low"] > record["close"]
    ):
        return False, "Invalid OHLC relationship"

    # Check volume
    if record["volume"] < 0:
        return False, "Negative volume"

    return True, "Valid record"



# Connect to Kafka Consumer
def deserialize_message(value):
    if value is None:
        raise ValueError("Received an empty Kafka message")
    return json.loads(value.decode("utf-8"))

consumer = KafkaConsumer(
    "market.raw",
    bootstrap_servers="localhost:9092",
    value_deserializer=deserialize_message,
    auto_offset_reset="earliest",
    group_id="market-validation-group-2"
)

# Connect to Kafka Producer
producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8")
)


# Sending Data as a producer to other topics - market_validated | market_quarantine
print("Waiting for market data...\n")

for message in consumer:
    record = message.value

    is_valid, reason = validate_record(record)

    if is_valid:
        producer.send("market.validated", value=record)
        print(f"VALIDATED: {record['ticker']}")

    else:
        record["rejection_reason"] = reason
        producer.send("market.quarantine", value=record)
        print(f"QUARANTINED: {record.get('ticker', 'UNKNOWN')} - {reason}")

    producer.flush()



