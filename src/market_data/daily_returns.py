from pyspark.sql import SparkSession
from pyspark.sql.window import Window
from pyspark.sql.functions import col, lag, round, stddev_samp

# Using logging instead of print statements.
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

spark = None

try:
    logging.info("Starting daily returns and volatility analysis.")

    spark = SparkSession.builder \
        .appName("SP500 Daily Returns") \
        .master("local[*]") \
        .getOrCreate()

    # Read market data
    df = spark.read.csv(
        "data/lake/silver/sp500_cleaned.csv",
        header=True,
        inferSchema=True
    )
    logging.info("Market data loaded successfully.")

    # Define window for each stock
    window = Window.partitionBy("ticker").orderBy("date")

    # Get previous day's adjusted closing price
    df = df.withColumn(
        "previous_adj_close",
        lag("adj_close").over(window)
    )

    # Calculate daily return percentage
    df = df.withColumn(
        "daily_return_pct",
        round(
            ((col("adj_close") - col("previous_adj_close"))
             / col("previous_adj_close")) * 100,
            4
        )
    )

    # Define a 20-trading-day rolling window
    rolling_window = Window.partitionBy("ticker") \
        .orderBy("date") \
        .rowsBetween(-19, 0)

    # Calculate rolling volatility
    df = df.withColumn(
        "volatility_20d",
        round(stddev_samp("daily_return_pct").over(rolling_window), 4)
    )

    # Display results
    df.select(
        "date",
        "ticker",
        "daily_return_pct",
        "volatility_20d"
    ).orderBy("ticker", "date").show(30)

    # Save analytical results as Parquet
    output_path = "data/lake/gold/daily_returns"

    df.select(
        "date",
        "ticker",
        "adj_close",
        "daily_return_pct",
        "volatility_20d"
    ).write.mode("overwrite").parquet(output_path)

    logging.info("Daily returns and volatility saved successfully.")
    logging.info("Output location: %s", output_path)

except Exception:
    logging.exception("Daily returns and volatility analysis failed.")
    raise

finally:
    if spark is not None:
        spark.stop()
        logging.info("Spark session stopped.")


