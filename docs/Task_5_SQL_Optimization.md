# Task 5: SQL Development & Optimization

**Status**: Completed
**Date**: 2025-12-15

## 1. Objective (What we did)
The goal of this task was to analyze the migrated Titanic data using advanced SQL techniques and optimize database performance. We moved beyond simple `SELECT` statements to build a robust analytical layer.

**We implemented:**
1.  **Analytical Queries** (`queries.sql`): Complex aggregation to understand survival rates and `JOIN`s to reconstruct the full passenger manifest.
2.  **Reusable Views** (`views.sql`): Created `v_passenger_details` to simplify reporting, hiding the complexity of joining 4 distinct tables.
3.  **Stored Procedures** (`procedures.sql`): Created `get_survival_prob` to encapsulate business logic (probability calculations) inside the database.

## 2. Analysis Results (What happened)
Running our SQL scripts revealed clear patterns in the data:

### Insight: Class Stratification
We aggregated survival rates by `class_id` and found a stark disparity:
-   **1st Class**: **62.96%** Survival Rate (High priority during evacuation).
-   **2nd Class**: **47.28%** Survival Rate.
-   **3rd Class**: **24.24%** Survival Rate (Lowest priority / furthest from deck).

*Why this happened*: This reflects the historical reality of the Titanic disaster where deck access and "women and children first" protocols heavily favored higher classes.

## 3. Performance Optimization (How we improved)

### The Problem
Searching for specific passengers (e.g., "Find Mr. Owen Harris Braund") in a large database can be slow if the database has to check every single row (a "Sequential Scan").

### The Solution: B-Tree Indexing
To improve performance, we created an Index on the `name` column in Task 3:
```sql
CREATE INDEX idx_passengers_name ON passengers(name);
```

### Verification (EXPLAIN ANALYZE)
We used the `EXPLAIN ANALYZE` command to ask Postgres *how* it executed our search query.

**Query**:
```sql
SELECT * FROM passengers WHERE name = 'Braund, Mr. Owen Harris';
```

**Execution Plan Result**:
```
Index Scan using idx_passengers_name on passengers  (cost=0.28..8.29 rows=1 ...
Execution Time: 2.960 ms
```

### Interpretation (Why it is better)
1.  **Index Scan**: The database used the `idx_passengers_name` index (like a phone book's alphabetical tabs) to jump directly to the record.
2.  **No Seq Scan**: It did *not* have to read all 891 rows.
3.  **Impact**: On this small dataset, the difference is milliseconds. On a dataset with 10 million rows, this optimization would be the difference between a **0.01s** query and a **5.0s** query.

## 4. Conclusion
By normalizing the schema (3NF) and applying strategic indexes, we ensured that:
1.  **Data Integrity** is preserved (Foreign Keys prevent orphan bookings).
2.  **Queries are fast** (Indexes support frequent search patterns).
3.  **Analysis is easy** (Views abstract the complexity).
