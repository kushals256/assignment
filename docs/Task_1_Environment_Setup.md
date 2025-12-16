# Task 1: Environment Setup & Tools

**Status**: Completed
**Date**: 2025-12-15

## 1. Implementation Choices

### Database: PostgreSQL (NeonDB)
NeonDB was used as a fully managed PostgreSQL service to avoid infrastructure complexity and focus on database design, ETL, and backend logic. It offers full PostgreSQL compatibility with minimal setup and is ideal for development and demonstration workflows.

### Backend & ETL: Python
Python was chosen for its strong support for data engineering tasks, including ETL pipelines, data validation, and automation. Its rich ecosystem (Pandas, Psycopg2) enables clean, maintainable, and scalable backend scripts while integrating seamlessly with PostgreSQL.

## 2. Implementation Steps
We followed a structured approach to set up the environment:
1.  **Project Scaffolding**: Created the directory structure (`etl`, `sql`, `scripts`, `docs`) to organize our work.
2.  **Secret Management**: Created a `.env` file to securely store the database connection string and configured `.gitignore` to prevent sensitive files (`.env`, `credentials.json`) from being pushed to version control.
3.  **Dependency Management**: Created a `requirements.txt` file and installed dependencies in a virtual environment (`venv`) to ensure a clean and reproducible setup.
4.  **Connectivity Scripts**: Wrote Python scripts (`test_db_connection.py` and `test_sheets_api.py`) to programmatically verify our access to NeonDB and Google Sheets.

## 3. Verification Results

### NeonDB Connection
Executed `scripts/test_db_connection.py` which confirmed the connection and retrieved the server version.

![NeonDB Connection Success](images/neondb_connection_success.png)

## 4. How to Run
1.  Activate virtual environment: `source venv/bin/activate`
2.  Test Database: `python scripts/test_db_connection.py`
