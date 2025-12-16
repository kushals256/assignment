# Task 4: ETL / Data Migration Pipeline

**Status**: Completed
**Date**: 2025-12-15

## 1. Pipeline Overview
We implemented a robust Python ETL pipeline (`etl/etl.py`) to migrate data from Google Sheets to NeonDB.

### Steps
1.  **Extract**: Used Google Sheets API to fetch raw Titanic data (891 rows).
2.  **Transform**:
    - Cleaned missing values (`Embarked` -> 'S').
    - Converted data types (Strings to Float/Int).
    - **Normalized** flat data into 3 dataframes: `Passengers`, `Tickets`, `Bookings`.
    - Deduplicated tickets (merged identical ticket numbers).
3.  **Load**:
    - Used `psycopg2.extras.execute_values` for high-performance batch insertion.
    - Implemented `ON CONFLICT` logic to handle re-runs (idempotency).

## 2. Transformation Logic
### Normalization
The critical part of this task was splitting the CSV into normalized tables:

```python
# Splitting Tickets (Deduplication)
tickets = df.groupby('Ticket').agg({
    'Fare': 'mean',
    'Pclass': 'first',
    'Cabin': 'first',
    'Embarked': 'first'
}).reset_index()
```

### Dependency Handling
Data was loaded in specific order to satisfy Foreign Key constraints:
1.  `ports` (Lookup)
2.  `passengers` (Parent)
3.  `tickets` (Parent, depends on Ports)
4.  `bookings` (Child, depends on Passengers & Tickets)

## 3. Execution Logs
From `logs/etl.log`:
```
Starting Extraction...
Extracted 891 rows.
Starting Transformation...
Transformed 891 passengers.
Transformed 681 unique tickets.
Transformed 891 bookings.
Starting Load Process...
Loading Passengers...
Loading Tickets...
Loading Bookings...
Load Complete! All data committed to DB.
```

## 4. Verification
- **Source Rows**: 891
- **DB Passengers**: 891
- **DB Tickets**: 681 (Correct, as many families shared tickets)
- **DB Bookings**: 891
