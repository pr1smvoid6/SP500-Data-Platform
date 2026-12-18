import streamlit as st
import requests
import pandas as pd


# Page configuration
st.set_page_config(
    page_title="S&P 500 Market Dashboard",
    page_icon="📈",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"


# API helper function
def fetch_api(endpoint):

    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        st.error(f"API request failed: {error}")
        return None


# Dashboard heading
st.title("📈 S&P 500 Market Dashboard")
st.caption("Historical market data and analytics overview")

st.divider()


# Backend connection
health = fetch_api("/health")

if health and health.get("status") == "healthy":
    st.success("FastAPI backend connected")
else:
    st.error("FastAPI backend unavailable")
    st.stop()


# Fetch analytics
performance = fetch_api(
    "/analytics/stock-performance?limit=1000"
)

daily_returns = fetch_api(
    "/analytics/daily-returns?limit=10"
)


if performance and daily_returns:

    performance_df = pd.DataFrame(
        performance["data"]
    )

    returns_df = pd.DataFrame(
        daily_returns["data"]
    )

    if not performance_df.empty and not returns_df.empty:

        # Calculate metrics
        total_stocks = performance_df["ticker"].nunique()

        latest_date = returns_df["date"].max()

        highest_stock = performance_df.iloc[0]

        lowest_stock = performance_df.iloc[-1]


        # Dashboard metrics
        st.subheader("Market Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Stocks",
            f"{total_stocks:,}"
        )

        col2.metric(
            "Latest Trading Date",
            str(latest_date)
        )

        col3.metric(
            "Top Performer",
            highest_stock["ticker"],
            f'{highest_stock["total_return_pct"]:.2f}%'
        )

        col4.metric(
            "Lowest Performer",
            lowest_stock["ticker"],
            f'{lowest_stock["total_return_pct"]:.2f}%'
        )

        st.divider()

        # Top performers table
        st.subheader("Top 10 Performing Stocks")

        top_stocks = performance_df.head(10)

        st.dataframe(
            top_stocks,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("No market data available.")

else:
    st.warning("Unable to load market analytics.")


# Stock Explorer
st.divider()
st.header("🔎 Stock Explorer")

if performance:

    # Get available stock tickers
    tickers = sorted(
        performance_df["ticker"].dropna().unique().tolist()
    )

    selected_ticker = st.selectbox(
        "Select a stock",
        tickers
    )

    if selected_ticker:

        # Fetch historical stock prices
        stock_data = fetch_api(
            f"/stocks?ticker={selected_ticker}&limit=1000"
        )

        # Fetch daily returns
        returns_data = fetch_api(
            f"/analytics/daily-returns?ticker={selected_ticker}&limit=1000"
        )

        if stock_data and returns_data:

            stock_df = pd.DataFrame(stock_data["data"])
            returns_df = pd.DataFrame(returns_data["data"])

            if not stock_df.empty:

                st.subheader(
                    f"{selected_ticker} - Historical Prices"
                )

                # Sort records by date
                stock_df = stock_df.sort_values(
                    "event_time"
                )

                st.dataframe(
                    stock_df,
                    use_container_width=True,
                    hide_index=True
                )

                # Adjusted closing price chart
                st.subheader("Adjusted Closing Price")

                price_chart = stock_df[
                    ["event_time", "adj_close"]
                ].copy()

                price_chart["event_time"] = pd.to_datetime(
                    price_chart["event_time"]
                )

                price_chart = price_chart.set_index("event_time")

                st.line_chart(price_chart)

            if not returns_df.empty:

                returns_df = returns_df.sort_values("date")

                st.subheader("Daily Returns")

                returns_chart = returns_df[
                    ["date", "daily_return_pct"]
                ].copy()

                returns_chart["date"] = pd.to_datetime(
                    returns_chart["date"]
                )

                returns_chart = returns_chart.set_index("date")

                st.bar_chart(returns_chart)

                st.subheader("20-Day Volatility")

                volatility_chart = returns_df[
                    ["date", "volatility_20d"]
                ].copy()

                volatility_chart["date"] = pd.to_datetime(
                    volatility_chart["date"]
                )

                volatility_chart = volatility_chart.set_index("date")

                st.line_chart(volatility_chart)

            if stock_df.empty and returns_df.empty:
                st.warning("No data available for this stock.")

else:
    st.warning("Stock performance data is unavailable.")


# Volume Analysis
st.divider()
st.header("📊 Trading Volume Analysis")

volume_data = fetch_api(
    "/analytics/volume-stats?limit=1000"
)

if volume_data:

    volume_df = pd.DataFrame(volume_data["data"])

    if not volume_df.empty:

        # Sort by total volume
        volume_df = volume_df.sort_values(
            by="total_volume",
            ascending=False
        )

        # Top 10 stocks
        top_volume = volume_df.head(10)

        st.subheader("Top 10 Stocks by Total Trading Volume")

        st.bar_chart(
            top_volume.set_index("ticker")["total_volume"]
        )

        # Volume metrics
        st.subheader("Volume Statistics")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Stocks Analysed",
            f"{volume_df['ticker'].nunique():,}"
        )

        col2.metric(
            "Highest Total Volume",
            f"{volume_df['total_volume'].max():,.0f}"
        )

        col3.metric(
            "Average Total Volume",
            f"{volume_df['total_volume'].mean():,.0f}"
        )

        # Detailed table
        st.subheader("Stock-wise Volume Statistics")

        st.dataframe(
            volume_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("No volume data available.")

else:
    st.warning("Unable to retrieve volume statistics.")


# Stock Explorer
st.divider()
st.header("🔎 Stock Explorer")

if performance:

    # Get available stock tickers
    tickers = sorted(
        performance_df["ticker"].dropna().unique().tolist()
    )

    selected_ticker = st.selectbox(
        "Select a stock",
        tickers,
        key="stock_explorer_ticker"
    )

    if selected_ticker:

        # Fetch historical stock prices
        stock_data = fetch_api(
            f"/stocks?ticker={selected_ticker}&limit=1000"
        )

        # Fetch daily returns
        returns_data = fetch_api(
            f"/analytics/daily-returns?ticker={selected_ticker}&limit=1000"
        )

        if stock_data and returns_data:

            stock_df = pd.DataFrame(stock_data["data"])
            returns_df = pd.DataFrame(returns_data["data"])

            if not stock_df.empty:

                # Convert dates
                stock_df["event_time"] = pd.to_datetime(
                    stock_df["event_time"], utc=True
                )

                # Date range filter
                min_date = stock_df["event_time"].min().date()
                max_date = stock_df["event_time"].max().date()

                st.subheader("📅 Filter by Date")

                selected_dates = st.date_input(
                    "Select date range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date
                )

                if len(selected_dates) == 2:

                    start_date, end_date = selected_dates

                    # Filter stock prices
                    filtered_stock = stock_df[
                        (stock_df["event_time"].dt.date >= start_date) &
                        (stock_df["event_time"].dt.date <= end_date)
                    ].copy()

                    # Filter daily returns
                    if not returns_df.empty:

                        returns_df["date"] = pd.to_datetime(
                            returns_df["date"]
                        ).dt.date

                        filtered_returns = returns_df[
                            (returns_df["date"] >= start_date) &
                            (returns_df["date"] <= end_date)
                        ].copy()

                    else:
                        filtered_returns = returns_df

                    st.caption(
                        f"Showing data from {start_date} to {end_date}"
                    )

                    # Historical prices
                    st.subheader(
                        f"{selected_ticker} - Historical Prices"
                    )

                    if not filtered_stock.empty:

                        st.dataframe(
                            filtered_stock.sort_values("event_time"),
                            use_container_width=True,
                            hide_index=True
                        )

                        # Adjusted closing price chart
                        st.subheader("Adjusted Closing Price")

                        price_chart = filtered_stock[
                            ["event_time", "adj_close"]
                        ].copy()

                        price_chart = price_chart.set_index("event_time")

                        st.line_chart(price_chart)

                    else:
                        st.info("No stock prices available for this date range.")

                    # Daily returns
                    if not filtered_returns.empty:

                        filtered_returns = filtered_returns.sort_values("date")

                        st.subheader("Daily Returns")

                        returns_chart = filtered_returns[
                            ["date", "daily_return_pct"]
                        ].copy()

                        returns_chart["date"] = pd.to_datetime(
                            returns_chart["date"]
                        )

                        returns_chart = returns_chart.set_index("date")

                        st.bar_chart(returns_chart)

                        # Volatility
                        st.subheader("20-Day Volatility")

                        volatility_chart = filtered_returns[
                            ["date", "volatility_20d"]
                        ].copy()

                        volatility_chart["date"] = pd.to_datetime(
                            volatility_chart["date"]
                        )

                        volatility_chart = volatility_chart.set_index("date")

                        st.line_chart(volatility_chart)

                    else:
                        st.info("No daily returns available for this date range.")

            else:
                st.warning("No data available for this stock.")

else:
    st.warning("Stock performance data is unavailable.")

# Download filtered stock data
st.divider()
st.subheader("📥 Download Stock Data")

if not filtered_stock.empty:

    stock_csv = filtered_stock.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Historical Prices",
        stock_csv,
        file_name=f"{selected_ticker}_historical_prices.csv",
        mime="text/csv",
        key="download_stock_prices"
    )

if not filtered_returns.empty:

    returns_csv = filtered_returns.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Daily Returns",
        returns_csv,
        file_name=f"{selected_ticker}_daily_returns.csv",
        mime="text/csv",
        key="download_stock_returns"
    )

# About the Dashboard
st.divider()

with st.expander("ℹ️ About This Dashboard"):

    st.markdown("""
    ### S&P 500 Market Data Platform

    This dashboard presents historical S&P 500 market data
    and analytics through a FastAPI backend and Streamlit frontend.

    **Dataset Information**
    - Stocks: 503 tickers
    - Historical period: January 2015 – November 2026
    - Data type: Daily OHLCV market data

    **Available Analytics**
    - Daily stock returns
    - 20-day rolling volatility
    - Trading volume statistics
    - Cumulative historical stock performance

    **Technology Stack**
    - Python
    - FastAPI
    - Streamlit
    - PostgreSQL
    - Apache Kafka
    - Apache Spark
    - Apache Airflow

    **Data Limitations**
    - Historical daily data, not live market data.
    - Historical constituent coverage may involve survivorship bias.
    - Historical returns do not guarantee future performance.
    """)