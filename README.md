# Log Intelligence & Device Monitoring Pipeline

![Python](https://img.shields.io/badge/Python-3.13-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)
![Docker](https://img.shields.io/badge/Docker-enabled-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-red)

A local Data Engineering project designed to simulate IoT/Edge device telemetry processing using a complete ETL workflow.

The platform collects semi-structured JSON logs, cleans and validates the data, stores it in PostgreSQL, and visualizes operational metrics through an interactive Streamlit dashboard.

# Features

- Automated ETL pipeline
- Synthetic IoT log generation
- Data cleaning & validation
- Regex-based error code extraction
- PostgreSQL star schema storage
- Pipeline observability & logging
- Interactive Streamlit dashboard
- Dockerized infrastructure


# Architecture

```text
Synthetic Log Generator
          ↓
      Raw JSON Logs
          ↓
    ETL Pipeline (Pandas)
          ↓
      PostgreSQL
          ↓
 Streamlit Dashboard

# Tech Stack

| Layer          | Technology                 |
| -------------- | -------------------------- |
| Language       | Python 3.13                |
| Database       | PostgreSQL 16              |
| Processing     | Pandas                     |
| Visualization  | Streamlit + Plotly Express |
| Infrastructure | Docker & Docker Compose    |
| Logging        | Python Logging Module      |


# Project Structure

```bash
project-root/
│
├── data/
│   └── raw/
│
├── sql/
│   └── init_db.sql
│
├── src/
│   ├── pipeline.py
│   └── app.py
│
├── generator.py
├── docker-compose.yml
├── requirements.txt
├── pipeline.log
└── README.md

# Quick Start

## 1. Clone Repository

```bash
git clone <your-repository-url>
cd <repository-name>
```


## 2. Start PostgreSQL Container

```bash
docker-compose up -d
```

The database schema is automatically initialized using:

```bash
sql/init_db.sql
```


## 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

## 4. Generate Sample Logs

```bash
python generator.py
```

This creates synthetic telemetry logs inside:

```bash
data/raw/
```

The generated data intentionally includes:

* duplicate records
* missing fields
* corrupted values
* anomaly spikes
* latency outliers

---

## 5. Run ETL Pipeline

```bash
python src/pipeline.py
```

The pipeline performs:

* data validation
* duplicate removal
* timestamp parsing
* regex extraction of error codes
* transformation & loading into PostgreSQL

Pipeline execution logs are written to:

```bash
pipeline.log
```

---

## 6. Launch Dashboard

```bash
python -m streamlit run src/app.py
```

Dashboard URL:

```text
http://localhost:8501
```

If Streamlit asks for an email address, leave it blank and press Enter.

---

# Database Schema

## Dimension Table

* `devices`

## Fact Table

* `device_events`

The schema follows a simplified Star Schema model optimized for analytical queries.

---

# Example Input Record

```json
{
  "timestamp": "2026-05-27T14:22:01Z",
  "device_id": "DEV-010",
  "device_type": "Gateway",
  "event_type": "ERROR",
  "message": "Connection timeout detected ERR_002",
  "duration_ms": 428
}
```

---

# Observability

Each pipeline execution is tracked with:

* processed record count
* failed record count
* execution status
* runtime errors
* validation statistics

Logs are stored in:

* `pipeline.log`
* `pipeline_runs` table

---

# Dashboard Metrics

The Streamlit dashboard provides:

* event severity distribution
* device health monitoring
* error frequency analysis
* latency trends
* failure timelines

