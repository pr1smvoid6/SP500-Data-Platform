# S&P 500 Market Data Platform

An end-to-end data engineering platform designed to process, validate, store, analyze, and visualize historical S&P 500 stock market data using modern data engineering technologies.

The platform simulates streaming market data using historical stock price records and integrates batch processing, message streaming, distributed analytics, workflow orchestration, API development, and monitoring.

---

## 1. Project Overview

This project implements a complete data pipeline using historical S&P 500 OHLCV stock market data.

The platform handles approximately **1.45 million stock price records across 503 tickers**, covering January 2015 to November 2026.

The system is designed to:

- Ingest historical stock market data.
- Validate and clean incoming records.
- Simulate real-time data streaming using Apache Kafka.
- Store structured market data in PostgreSQL.
- Perform distributed analytics using Apache Spark.
- Organize data into a Bronze, Silver, and Gold data lake architecture.
- Orchestrate processing workflows using Apache Airflow.
- Expose market data and analytics through FastAPI.
- Visualize market information using Streamlit.
- Monitor API performance using Prometheus and Grafana.

## 2. Architecture

```text
              Historical S&P 500 Dataset
                         |
                         v
                Data Ingestion
                         |
                         v
               Data Cleaning
                         |
                         v
                Standardization
                         |
                         v
                  Apache Kafka
                         |
             +-----------+-----------+
             |                       |
             v                       v
       PostgreSQL              Data Validation
             |                       |
             v                       v
       Apache Spark          Quarantine Records
             |
             v
       Data Lake Storage
       Bronze / Silver / Gold
             |
             v
       Apache Airflow
       Workflow Orchestration
             |
             v
          FastAPI
          REST API
             |
             v
        Streamlit Dashboard
             |
             v
       Market Data Analytics


       Monitoring Architecture

       FastAPI Metrics
             |
             v
         Prometheus
             |
             v
           Grafana
```

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| PostgreSQL | Relational database |
| Apache Kafka | Simulated streaming and message processing |
| Apache Spark | Distributed data processing |
| Apache Airflow | Workflow orchestration |
| FastAPI | REST API development |
| Streamlit | Interactive dashboard |
| Prometheus | Metrics collection and storage |
| Grafana | Monitoring and visualization |
| Docker | Containerization |
| Pandas | Data manipulation |
| PyArrow | Parquet processing |

## 4. Data Source

The project uses historical S&P 500 stock market data containing OHLCV information.

Dataset characteristics:

| Attribute | Details |
|---|---|
| Total records | 1,450,663 |
| Number of tickers | 503 |
| Columns | 8 |
| Start date | 2015-01-02 |
| End date | 2026-11-30 |
| Clean records | 1,450,662 |
| Quarantined records | 1 |

OHLCV represents:

- Open
- High
- Low
- Close
- Volume

One invalid record was identified during data quality processing and moved to quarantine.

**Data limitation:** The dataset is historical. Kafka is used to simulate streaming ingestion rather than consuming a live market feed. Historical constituent coverage may also introduce survivorship bias.

## 5. Data Engineering Pipeline

### Data Ingestion and Cleaning

Historical stock price records are ingested and processed using Python.

The cleaning process checks data validity and separates invalid records into a quarantine dataset.

### Data Standardization

Cleaned records are converted into a standardized JSONL format with consistent event fields and schema information.

### Kafka Streaming

Apache Kafka is used to simulate streaming ingestion.

The project uses the following topics:

- `market.raw`
- `market.validated`
- `market.quarantine`

Historical records are published as messages to simulate a streaming environment.

### PostgreSQL

Validated stock market records are stored in PostgreSQL.

The database uses:

- Primary key constraints.
- Event identifiers.
- Indexing on important query columns.
- Idempotent ingestion to prevent duplicate records during reruns.

### Apache Spark

Spark performs distributed analytics on the historical stock market dataset.

Analytics include:

- Daily returns.
- Volume statistics.
- Stock performance rankings.

Analytical outputs are stored in Parquet format.

### Data Lake

The data lake follows a layered architecture:

| Layer | Purpose |
|---|---|
| Bronze | Raw ingested data |
| Silver | Cleaned and standardized data |
| Gold | Analytical datasets |
| Quarantine | Invalid records |

### Apache Airflow

Airflow orchestrates the processing workflow through a DAG named:

`sp500_data_pipeline`

The workflow includes:

1. Data cleaning.
2. Data standardization.
3. Data lake management.
4. Daily returns analysis.
5. Volume analysis.
6. Stock performance analysis.

## 6. API Development

FastAPI provides REST endpoints for accessing market data and analytical outputs.

| Endpoint | Description |
|---|---|
| `/` | API root |
| `/health` | Application health |
| `/db-health` | Database connectivity |
| `/stocks` | Historical stock records |
| `/analytics/daily-returns` | Daily return analytics |
| `/analytics/volume-stats` | Trading volume statistics |
| `/analytics/stock-performance` | Stock performance rankings |
| `/metrics` | Prometheus monitoring metrics |

Interactive API documentation is available through Swagger UI.

## 7. Dashboard

The Streamlit dashboard provides an interactive interface for exploring market data.

Features include:

- Market overview.
- Stock explorer.
- Historical adjusted closing price charts.
- Daily return analysis.
- 20-day volatility visualization.
- Volume analysis.
- Stock performance rankings.
- CSV exports.
- API health information.

## 8. Monitoring and Observability

The platform uses Prometheus and Grafana to monitor FastAPI application performance.

**Prometheus**
- Collects API metrics.
- Stores time-series measurements.
- Scrapes the FastAPI `/metrics` endpoint every 5 seconds.

**Grafana**

The monitoring dashboard displays:

- Total API requests.
- Requests per second.
- Average API response time.
- API error rate.
- Requests by endpoint.
- Average response time by endpoint.

Both applications run in separate Docker containers.

## 9. Project Structure

```text
SP500_Data_Platform/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── lake/
│       ├── bronze/
│       ├── silver/
│       ├── gold/
│       └── quarantine/
│
├── src/
│   ├── market_data/
│   ├── api/
│   │   └── main.py
│   └── dashboard/
│       └── app.py
│
├── monitoring/
│   └── prometheus.yml
│
├── .venv/
├── .gitignore
├── .env
└── README.md
```

Additional scripts, Airflow DAGs, analytics outputs, and configuration files are maintained in their respective project directories.

## 10. Running the Application

### Prerequisites

- Python
- PostgreSQL
- Docker Desktop
- Apache Kafka
- Apache Spark
- Apache Airflow

### Start FastAPI

Activate the Windows Python virtual environment:

```cmd
.venv\Scripts\activate
```

Run:

```cmd
uvicorn src.api.main:app --reload
```

API:

`http://127.0.0.1:8000`

Swagger documentation:

`http://127.0.0.1:8000/docs`

### Start Streamlit

Open another Windows terminal and activate the same environment.

Run:

```cmd
streamlit run src/dashboard/app.py
```

Dashboard:

`http://localhost:8501`

### Start Monitoring Services

Start Docker Desktop and run the Prometheus and Grafana containers if they are not already running.

Prometheus:

`http://localhost:9090`

Grafana:

`http://localhost:3000`

Prometheus scrapes FastAPI metrics through the configured endpoint.

### Airflow

Airflow is installed in the WSL environment and uses a separate Python virtual environment.

The DAG is named:

`sp500_data_pipeline`

Follow the Airflow configuration and startup instructions maintained in the project environment.

## 11. Key Engineering Considerations

- Data validation and quarantine handling.
- Idempotent database ingestion.
- Structured data standardization.
- Distributed analytical processing.
- Layered data lake organization.
- Workflow orchestration.
- API-based data access.
- Application monitoring and observability.

## 12. Current Limitations

- Kafka streaming is simulated using historical data.
- No external live market data provider is currently integrated.
- The project currently runs locally rather than on a cloud infrastructure.
- Historical S&P 500 constituent data may contain survivorship bias.
- Stock performance metrics should not be interpreted as investment recommendations.

## 13. Future Improvements

Potential extensions include:

- Cloud-based data lake storage using AWS S3.
- Cloud deployment and managed infrastructure.
- Live market data ingestion.
- Automated testing and CI/CD.
- Advanced alerting and monitoring.
- Improved pipeline recovery and fault tolerance.

---

## Project Status

The core data engineering pipeline, API, dashboard, orchestration, and monitoring components have been implemented locally.

**Project focus:** End-to-end data engineering, simulated streaming, distributed processing, analytics, orchestration, and observability.

