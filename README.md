# Data Engineering & Automation Project
**Google Sheets to NeonDB (PostgreSQL) Migration**

## 📌 Project Overview
This project implements a robust **Data Engineering Pipeline** that migrates manual workflows from Google Sheets to a modern PostgreSQL (NeonDB) warehouse. It demonstrates:
-   **ETL Pipelines**: Automated extraction, transformation, and loading using Python.
-   **Data Modeling**: 3NF Normalized Schemas for data integrity.
-   **Automation**: Google Apps Scripts for real-time input validation.
-   **Optimization**: Materialized Views and Indexing for performance (up to 18x speedup).

## 📂 Project Structure

### 1. ETL Pipelines (`/etl`)
Scripts that move data from Sheets to DB.
-   `etl.py`: Main pipeline for the **Titanic** dataset.
-   `etl_startups.py`: Pipeline for **Startups** (handles messy currency parsing).
-   `etl_countries.py`: Pipeline for **Countries** (geographic data).

### 2. Database Objects (`/sql`)
SQL Definitions for NeonDB.
-   `schema.sql`: Core Titanic schema (passengers, tickets, bookings).
-   `task7_schema.sql`: Schema for Startups (includes Materialized View) & Countries.
-   `seed.sql`: Initial static data (Ports).
-   `queries.sql`: Analytical queries for reporting.
-   `views.sql`: Standard SQL Views.
-   `procedures.sql`: Stored Procedures/Functions.

### 3. Google Apps Scripts (`/scripts/*.js`)
JavaScript code deployed to Google Sheets.
-   `app_script.js`: Titanic Sheet automation (Age/Sex validation).
-   `app_script_startups.js`: Funding format validation (`$1.4B`).
-   `app_script_countries.js`: Lat/Lon coordinate validation.

### 4. Utility Scripts (`/scripts/*.py`)
Helper tools for maintenance and testing.
-   `test_db_connection.py`: Verifies NeonDB connectivity.
-   `audit_data.py`: Analyzes raw data quality.
-   `benchmark_task7.py`: Performance test (Materialized View vs Join).
-   `benchmark_countries.py`: Performance test (Index vs Seq Scan).
-   `apply_schema.py`: Deploys SQL schemas to the DB.

### 5. Documentation (`/docs`)
Detailed guides for each task.
-   `Task_1_Environment_Setup.md`: Setup guide.
-   `Task_2_Data_Audit.md`: Data analysis report.
-   `Task_3_Database_Design.md`: ER Diagram and Schema docs.
-   `Task_4_ETL_Pipeline.md`: ETL architecture docs.
-   `Task_5_SQL_Optimization.md`: SQL performance tuning docs.
-   `Task_6_App_Script.md`: Guide for deploying Titanic App Script.
-   `Task_7_Public_Datasets.md`: Results for Startups/Countries datasets.

---

## 🚀 How to Run

### Prerequisites
-   Python 3.9+
-   PostgreSQL (NeonDB) connection string.
-   Google Service Account (`credentials.json`).

### 1. Setup Environment
```bash
# Install dependencies
pip install -r requirements.txt

# Configure Environment
# Create .env file with:
# DATABASE_URL=postgres://...
# GOOGLE_APPLICATION_CREDENTIALS=credentials.json
```

### 2. Run ETL Pipelines
```bash
# Run Titanic Pipeline
python etl/etl.py

# Run Startups Pipeline
python etl/etl_startups.py

# Run Countries Pipeline
python etl/etl_countries.py
```

### 3. Run Benchmarks
See the performance gains yourself:
```bash
python scripts/benchmark_task7.py
```

---

## ⚡ Features & Results

| Feature | Description | Result |
| :--- | :--- | :--- |
| **Normalization** | Reorganized flat sheets into 3NF. | Reduced data redundancy. |
| **Input Validation** | App Scripts prevent bad data entry. | "Garbage In" eliminated at source. |
| **Materialized Views** | Pre-calculated Aggregates for Startups. | **18x Faster** Queries. |
| **Indexing** | Added B-Tree Index on Country Names. | **10x Faster** Query Planning. |

---

## 📝 Author
**Kushal Sacharya**
*Data Engineering Assignment - December 2025*
