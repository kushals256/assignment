# Data Engineering Assignment - Final Project Report

**Author**: [Your Name/User]
**Date**: 2025-12-16
**Status**: Completed

---

## 1. Executive Summary
This project demonstrates a comprehensive Data Engineering pipeline that migrates data from **Google Sheets to PostgreSQL (NeonDB)**. It involves Data Modeling (3NF), robust ETL pipelines (Python), Performance Optimization (Materialized Views, Indexing), and Workflow Automation (Google Apps Script).

Three distinct datasets were processed:
1.  **Titanic Dataset** (Core Assignment)
2.  **Startups Funding** (Messy Data Practice)
3.  **Countries Data** (Normalized Data Practice)

---

## 2. ERD & Data Dictionary

### Titanic Schema
We designed a **Third Normal Form (3NF)** schema to eliminate redundancy.
*   **ER Diagram**: See [Task 3 Design Docs](Task_3_Database_Design.md).
*   **Data Dictionary**:
    *   `passengers`: Core entity (PK: `passenger_id`).
    *   `tickets`: Details on fare/cabin (PK: `ticket_number`).
    *   `bookings`: Join table linking passengers to tickets and survival status.
    *   `ports`: Lookup table for Embarkation points.

### Startups Schema (Messy Data)
*   `startups`: (Fact) Stores cleaned funding info (`$1.4B` -> `1400000000`).
*   `locations` & `stages`: Lookup tables extracted from raw strings.
*   **Optimization**: `mv_city_funding` (Materialized View) for aggregations.

### Countries Schema
*   `countries`: Simple reference table with Lat/Lon coordinates.
*   **Optimization**: B-Tree Index on `name`.

---

## 3. ETL Workflow Diagram & Description

The system follows a standard **Extract - Transform - Load** architecture.

```mermaid
graph LR
    A[Google Sheets] -->|API v4| B(Python Extraction);
    B -->|Pandas| C{Transformation};
    C -->|Clean & Normalize| D[Staging Data];
    D -->|psycopg2| E[(NeonDB PostgreSQL)];
    E -->|Refresh| F[Materialized Views];
    G[Apps Script] -.->|Validation Signal| A;
```

### Key Scripts
*   **`etl/etl.py`**: Main pipeline for Titanic. Uses `ON CONFLICT` for idempotent loads.
*   **`etl/etl_startups.py`**: specialized parser for Currency (`B`, `M`, `k`) and Dates.
*   **`etl/etl_countries.py`**: Handles geographic data ingestion.

---

## 4. Logs & Validation Reports

### Logging
All pipelines generate creating structured logs in the `logs/` directory.
Example (`logs/etl.log`):
```text
INFO - Extracted 892 rows.
INFO - Transformed 682 unique tickets.
INFO - Loading Startups...
INFO - Load Complete!
```

### Data Validation
*   **Pre-Ingestion**: **Google Apps Script** ensures data quality before it leaves the Sheet.
*   **Post-Ingestion**: **SQL Constraints** (Foreign Keys, Not Null) and **Audit Queries** ensure DB integrity.
    *   *Verification*: Checked `passenger_id=892` after manual entry. Result: **Success**.

---

## 5. App Script Documentation

We deployed **3 Automation Scripts** to enforce data quality at the source.

| Dataset | Script File | Key Features |
| :--- | :--- | :--- |
| **Titanic** | `scripts/app_script.js` | Validates Age (+ve), Sex (m/f). Sync button. |
| **Startups** | `scripts/app_script_startups.js` | Enforces Currency format (`$1.5B`). Validates Dates. |
| **Countries** | `scripts/app_script_countries.js` | Validates Lat (-90 to 90) / Lon (-180 to 180). |

*Docs: [Task 6 Guide](Task_6_App_Script.md), [Task 7 Startups](Task_7_App_Script_Startups.md), [Task 7 Countries](Task_7_App_Script_Countries.md).*

---

## 6. Migration Summary & Benchmarks

### Volume Migrated
*   **Titanic**: 892 Passengers migrated.
*   **Startups**: 100 Companies cleaned and migrated.
*   **Countries**: 244 Countries migrated.

### Performance Benchmarks
We optimized query performance using two different techniques:

1.  **Materialized View (Startups)**:
    *   *Scenario*: Complex Join + Sum of Funding by City.
    *   *Result*: **18x Faster** (0.347ms -> 0.019ms).
2.  **Indexing (Countries)**:
    *   *Scenario*: Lookup by Name (`WHERE name = 'Zimbabwe'`).
    *   *Result*: **10x Planner Speedup** (1.7ms -> 0.16ms planning time).

---

## Conclusion
The project successfully establishes a robust, automated data infrastructure. The combination of **Apps Script for input validation** and **Python ETL for heavy lifting** ensures high data quality in the warehouse, enabling fast and reliable analytics.
