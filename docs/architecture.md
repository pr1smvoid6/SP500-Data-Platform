# System Architecture

## 1. Overview

The **S&P 500 Market Data Platform** is a local data engineering project designed to process, store, analyze, and visualize historical S&P 500 stock market data.

The platform combines batch processing, simulated streaming, distributed analytics, workflow orchestration, API development, and monitoring.

It uses historical OHLCV (Open, High, Low, Close, Volume) data to simulate a market data pipeline.

## 2. High-Level Architecture

The platform consists of the following major components:

1. Data Source – Historical S&P 500 stock price dataset.
2. Data Processing – Python-based cleaning and standardization.
3. Streaming Layer – Apache Kafka for simulated event streaming.
4. Database – PostgreSQL for structured market data storage.
5. Distributed Processing – Apache Spark for analytical processing.
6. Data Lake – Bronze, Silver, Gold, and Quarantine layers.
7. Orchestration – Apache Airflow for workflow management.
8. API Layer – FastAPI for accessing market data and analytics.
9. Dashboard – Streamlit for interactive data visualization.
10. Monitoring – Prometheus and Grafana for application monitoring.

## 3. Architecture Diagram

```text
                 HISTORICAL S&P 500 DATA
                           |
                           v
                 DATA CLEANING (Python)
                           |
                    +------+------+
                    |             |
                    v             v
              Standardization   Quarantine
                    |
              +-----+------+
              |            |
              v            v
          Kafka Topics   PostgreSQL
              |            |
              v            |
       Streaming Simulation |
                           |
                           v
                   Apache Spark
                           |
                           v
                    DATA LAKE
               +-----------+-----------+
               |           |           |
             Bronze      Silver       Gold
                                       |
                                       v
                               Analytical Parquet
                                       |
                                       v
                                  FastAPI
                                       |
                                       v
                                  Streamlit
                                  Dashboard

             Apache Airflow
          Orchestrates pipeline tasks

             Prometheus
                  |
                  v
               Grafana
```

*Note: The diagram represents the platform's major components. Kafka streaming, PostgreSQL storage, and Spark/data lake processing are separate processing paths within the overall system.*

## 4. Component Description

### 4.1 Data Source

The project uses a historical S&P 500 stock price dataset.

Dataset characteristics:

- Total records: 1,450,663
- Number of columns: 8
- Number of tickers: 503
- Date range: 2015-01-02 to 2026-11-30
- Data type: Historical OHLCV stock market data

### 4.2 Data Cleaning and Standardization

Python scripts perform initial data processing.

Responsibilities:

- Standardizing column names and formats.
- Checking missing or invalid values.
- Identifying invalid OHLC records.
- Separating invalid records into quarantine.
- Generating standardized JSONL files.

The cleaning process produced:

- Clean records: 1,450,662
- Quarantined records: 1

### 4.3 Apache Kafka

Kafka provides the simulated streaming layer.

The project uses three topics:

- `market.raw`
- `market.validated`
- `market.quarantine`

Historical records are published with a delay to simulate a continuous stream of market events.

This is a streaming simulation using historical data, not a live market feed.

### 4.4 PostgreSQL

PostgreSQL stores structured stock market records.

Database details:

- Database: `sp500_market`
- Main table: `stock_prices`
- Primary key: `event_id`
- Indexes on `event_time` and `ticker`

The database supports structured queries and API access.

### 4.5 Apache Spark

Apache Spark performs distributed analytical processing.

The project generates three major analytical datasets:

- Daily Returns
- Volume Statistics
- Stock Performance

These outputs are stored in Parquet format for efficient analytical access.

### 4.6 Data Lake

The local data lake follows a layered architecture.

| Layer | Purpose |
|---|---|
| Bronze | Raw source data |
| Silver | Cleaned and standardized data |
| Gold | Analytical outputs |
| Quarantine | Invalid or rejected records |

This structure separates raw data, processed data, analytical results, and rejected records.

### 4.7 Apache Airflow

Airflow orchestrates the data processing workflow.

The DAG is named:

`sp500_data_pipeline`

The workflow contains the following tasks:

1. `clean_data`
2. `standardize_data`
3. `manage_data_lake`
4. `daily_returns`
5. `volume_analysis`
6. `stock_performance`

The tasks execute in sequence. Retries are configured to help handle task failures.

### 4.8 FastAPI

FastAPI provides REST endpoints for accessing database records and analytical outputs.

Main endpoints:

- `/` – API information
- `/health` – Application health
- `/db-health` – Database connectivity
- `/stocks` – Stock records
- `/analytics/daily-returns` – Daily return data
- `/analytics/volume-stats` – Volume statistics
- `/analytics/stock-performance` – Stock performance
- `/metrics` – Prometheus metrics

### 4.9 Streamlit

Streamlit provides the user-facing dashboard.

Main sections:

- Market Overview
- Stock Explorer
- Volume Analysis
- Performance Rankings
- API Health Information

The dashboard communicates with the FastAPI backend to retrieve data.

### 4.10 Monitoring

The monitoring system uses:

**Prometheus**
- Collects application metrics.
- Scrapes the FastAPI `/metrics` endpoint.
- Tracks request counts, response times, and errors.

**Grafana**
- Visualizes collected metrics.
- Displays API request activity.
- Shows response times and error rates.
- Provides endpoint-level monitoring.

## 5. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Streaming | Apache Kafka |
| Database | PostgreSQL |
| Distributed Processing | Apache Spark |
| Data Storage | Parquet |
| Workflow Orchestration | Apache Airflow |
| Backend API | FastAPI |
| Dashboard | Streamlit |
| Monitoring | Prometheus |
| Visualization | Grafana |
| Containerization | Docker |
| Development Environment | Windows + WSL Ubuntu |

## 6. Design Decisions

### Local-First Architecture

The platform was developed locally to avoid unnecessary