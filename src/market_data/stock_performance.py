from pyspark.sql import SparkSession
from pyspark.sql.window import Window
from pyspark.sql.functions import col, first, last, round
from pyspark.sql.functions import min_by, max_by

# Using Logging instead of Print Statements
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

spark = None

try:
    logging.info("Starting stock performance analysis.")

    spark = SparkSession.builder \
        .appName("SP500 Stock Performance") \
        .master("local[*]") \
        .getOrCreate()

    # Read market data
    df = spark.read.csv(
        "data/lake/silver/sp500_cleaned.csv",
        header=True,
        inferSchema=True
    )

    logging.info("Market data loaded successfully.")

    # Get first and last adjusted closing prices
    performance = df.groupBy("ticker").agg(
        min_by("adj_close", "date").alias("starting_price"),
        max_by("adj_close", "date").alias("ending_price")
    )

    # Calculate total percentage return
    performance = performance.withColumn(
        "total_return_pct",
        round(
            ((col("ending_price") - col("starting_price"))
             / col("starting_price")) * 100,
            2
        )
    )

    # Display top-performing stocks
    performance.orderBy(
        col("total_return_pct").desc()
    ).show(20)

    # Save stock performance as Parquet
    output_path = "data/lake/gold/stock_performance"

    performance.write.mode("overwrite").parquet(output_path)

    logging.info("Stock performance saved successfully.")
    logging.info("Output location: %s", output_path)

except Exception:
    logging.exception("Stock performance analysis failed.")
    raise

finally:
    if spark is not None:
        spark.stop()
        logging.info("Spark session stopped.")