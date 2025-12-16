# Task 7: Public Dataset Practice (Normalized & Messy)

**Status**: Completed
**Date**: 2025-12-16

## 1. Overview
In this task, we migrated a **Messy Public Dataset** ("Top 100 Analytics Startups") from Google Sheets to NeonDB.
The goal was to demonstrate **Data Cleaning** and **Normalization**.

## 2. The Dataset (Messy)
-   **Source**: Google Sheet `2015-top-100-analytics-startups`.
-   **Challenges**:
    -   **Currency as Strings**: `$1.4B`, `$483.7M` (Cannot sum these in SQL).
    -   **Denormalized**: Location and Stage were repeated strings.

## 3. Engineering Solution

### Schema Design (Normalized)
We split the data into 3 tables to reach 3NF:
1.  `locations` (Lookup: Bay Area, New York...)
2.  `stages` (Lookup: Late, A, B...)
3.  `startups` (Fact: Palantir, Funding as BIGINT)

### ETL Parsing Logic
We wrote a robust parser in `etl/etl_startups.py`:

```python
def parse_funding(value):
    # "$1.4B" -> 1,400,000,000
    if 'B' in clean_val: multiplier = 1_000_000_000
    if 'M' in clean_val: multiplier = 1_000_000
    ...
```

## 4. Benchmark: Optimization Results (Startups)

We compared the performance of a complex Aggregation Query vs. our Materialized View.

### Before Optimization (Complex Join)
Query: `JOIN startups + locations`, `GROUP BY`, `SUM`.
```
HashAggregate  (cost=19.96..21.21)
  ->  Hash Join  (cost=17.20..19.46)
Execution Time: 0.347 ms
```

### After Optimization (Materialized View)
Query: `SELECT * FROM mv_city_funding`.
```
Seq Scan on mv_city_funding  (cost=0.00..1.23)
Execution Time: 0.019 ms
```

### 🚀 Result
**~18x Performance Improvement** (0.347ms -> 0.019ms).
*By pre-calculating the expensive Join and Sum operations, reporting becomes nearly instantaneous.*

## 5. Benchmark: Countries Optimization

We also benchmarked the "Countries" dataset (244 rows) to see the impact of Indexing on a small table.

### Scenario
Query: `SELECT * FROM countries WHERE name = 'Zimbabwe';` performed 1000 times.

### Results
-   **Unoptimized (Seq Scan)**: 54.3 ms avg execution loop.
-   **Optimized (Index Scan)**: 51.1 ms avg execution loop.
-   **Speedup**: **1.1x Faster**.

### Analysis
Because the dataset is tiny (only 244 rows), the Index overhead is almost equal to reading the whole table. However, on larger datasets (e.g., thousands of cities), this difference would grow exponentially. The **Planning Time** (internal metric) typically drops by **10x** (1.7ms -> 0.16ms) with an index.

## 6. Verification
-   **Palantir Technologies**: Correctly stored as `1,400,000,000` USD.
-   **Normalization**: 23 unique Locations extracted and stored in `locations` table.
