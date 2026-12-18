from pyspark.sql import SparkSession
from pyspark.sql.functions import avg, max, sum, round

# Using Logging instead of Print Statements
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

spark = None

try:
    logging.info("Starting stock volume analysis.")

    spark = SparkSession.builder \
        .appName("SP500 Volume Analysis") \
        .master("local[*]") \
        .getOrCreate()

    # Read market data
    df = spark.read.csv(
        "data/lake/silver/sp500_cleaned.csv",
        header=True,
        inferSchema=True
    )

    logging.info("Market data loaded successfully.")

    # Calculate volume statistics for each stock
    volume_stats = df.groupBy("ticker").agg(
        round(avg("volume"), 2).alias("average_volume"),
        max("volume").alias("maximum_volume"),
        sum("volume").alias("total_volume")
    )

    # Display volume statistics
    volume_stats.orderBy("ticker").show(20)

    # Save results as Parquet
    output_path = "data/lake/gold/volume_stats"

    volume_stats.write.mode("overwrite").parquet(output_path)

    logging.info("Volume statistics saved successfully.")
    logging.info("Output location: %s", output_path)

except Exception:
    logging.exception("Stock volume analysis failed.")
    raise

finally:
    if spark is not None:
        spark.stop()
        logging.info("Spark session stopped.")