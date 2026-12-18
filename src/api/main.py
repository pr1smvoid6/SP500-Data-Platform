import os
from pathlib import Path

import pandas as pd

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query


# Load environment variables from project root
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


app = FastAPI(
    title="S&P 500 Market Data API",
    description="API for accessing S&P 500 market data and analytics.",
    version="1.0.0"
)

# Establishing Prometheus
from prometheus_fastapi_instrumentator import Instrumentator
Instrumentator().instrument(app).expose(app)


# Database connection function
def get_db_connection():
    try:
        connection = psycopg.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        )
        return connection

    except psycopg.Error:
        raise HTTPException(
            status_code=500,
            detail="Database connection failed."
        )


@app.get("/")
def home():
    return {
        "message": "S&P 500 Market Data API is running!",
        "status": "healthy"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/db-health")
def database_health():

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()

            if result is None:
                raise HTTPException(
                    status_code=500,
                    detail="Database health check returned no result."
                )

        return {
            "database": "connected",
            "test_query": result[0]
        }

    finally:
        connection.close()


@app.get("/stocks")
def get_stocks(
    ticker: str | None = None,
    limit: int = Query(default=100, ge=1, le=1000)
):

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            if ticker:
                cursor.execute(
                    """
                    SELECT *
                    FROM stock_prices
                    WHERE ticker = %s
                    ORDER BY event_time DESC
                    LIMIT %s
                    """,
                    (ticker.upper(), limit)
                )

            else:
                cursor.execute(
                    """
                    SELECT *
                    FROM stock_prices
                    ORDER BY event_time DESC
                    LIMIT %s
                    """,
                    (limit,)
                )

            rows = cursor.fetchall()

            columns = [desc.name for desc in cursor.description]

            records = [
                dict(zip(columns, row))
                for row in rows
            ]

            return {
                "count": len(records),
                "data": records
            }

    finally:
        connection.close()



@app.get("/analytics/daily-returns")
def get_daily_returns(
    ticker: str | None = None,
    limit: int = Query(default=100, ge=1, le=1000)
):

    file_path = (
        BASE_DIR / "data" / "lake" / "gold" / "daily_returns"
    )

    try:
        if not file_path.is_dir():
            raise HTTPException(
                status_code=404,
                detail="Daily returns dataset not found."
            )

        df = pd.read_parquet(file_path)

        if ticker:
            df = df[
                df["ticker"] == ticker.upper()
            ]

        df = df.sort_values(
            by=["date", "ticker"],
            ascending=[False, True]
        )

        df = df.head(limit)

        records = df.to_dict(orient="records")

        return {
            "count": len(records),
            "data": records
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve daily returns data."
        )


@app.get("/analytics/volume-stats")
def get_volume_stats(
    ticker: str | None = None,
    limit: int = Query(default=100, ge=1, le=1000)
):

    file_path = (
        BASE_DIR / "data" / "lake" / "gold" / "volume_stats"
    )

    try:
        if not file_path.is_dir():
            raise HTTPException(
                status_code=404,
                detail="Volume statistics dataset not found."
            )

        df = pd.read_parquet(file_path)

        if ticker:
            df = df[
                df["ticker"] == ticker.upper()
            ]

        df = df.sort_values(
            by="total_volume",
            ascending=False
        )

        df = df.head(limit)

        records = df.to_dict(orient="records")

        return {
            "count": len(records),
            "data": records
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve volume statistics."
        )


@app.get("/analytics/stock-performance")
def get_stock_performance(
    ticker: str | None = None,
    limit: int = Query(default=100, ge=1, le=1000)
):

    file_path = (
        BASE_DIR / "data" / "lake" / "gold" / "stock_performance"
    )

    try:
        if not file_path.is_dir():
            raise HTTPException(
                status_code=404,
                detail="Stock performance dataset not found."
            )

        df = pd.read_parquet(file_path)

        if ticker:
            df = df[
                df["ticker"] == ticker.upper()
            ]

        df = df.sort_values(
            by="total_return_pct",
            ascending=False
        )

        df = df.head(limit)

        records = df.to_dict(orient="records")

        return {
            "count": len(records),
            "data": records
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve stock performance data."
        )
