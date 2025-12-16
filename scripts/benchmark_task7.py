import time
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv("DATABASE_URL")

def benchmark():
    print("--- Benchmarking Task 7 Optimization ---")
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    # 1. Before Optimization: Complex Join & Aggregate
    # Calculating total funding by location from scratch
    start_time = time.time()
    for _ in range(50): # Run 50 times to get average/noticeable lag
        cur.execute("""
            SELECT l.location_name, SUM(s.total_funding_usd)
            FROM startups s
            JOIN locations l ON s.location_id = l.location_id
            GROUP BY l.location_name
            ORDER BY SUM(s.total_funding_usd) DESC;
        """)
    end_time = time.time()
    avg_raw = (end_time - start_time) / 50 * 1000 # ms
    print(f"Raw Query (Complex Join) Avg Time: {avg_raw:.4f} ms")

    # 2. After Optimization: Materialized View
    start_time = time.time()
    for _ in range(50):
        cur.execute("SELECT * FROM mv_city_funding;")
    end_time = time.time()
    avg_mv = (end_time - start_time) / 50 * 1000 # ms
    print(f"Materialized View Avg Time:     {avg_mv:.4f} ms")

    improvement = avg_raw / avg_mv
    print(f"Speed Improvement: {improvement:.1f}x Faster")
    
    conn.close()

if __name__ == "__main__":
    benchmark()
