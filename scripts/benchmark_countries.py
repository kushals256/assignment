import time
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv("DATABASE_URL")

def benchmark_countries():
    print("--- Benchmarking Countries Dataset (Index Optimization) ---")
    conn = psycopg2.connect(DB_URL)
    conn.autocommit = True
    cur = conn.cursor()

    # 1. Setup: Ensure no index initially
    print("Cleaning up old index...")
    try:
        cur.execute("DROP INDEX IF EXISTS idx_countries_name;")
    except:
        pass

    # 2. Before Optimization
    print("\n1. Running Unoptimized Search (1000 times)...")
    start_time = time.time()
    for _ in range(1000):
        # Searching for a specific country forces a scan
        cur.execute("SELECT * FROM countries WHERE name = 'Zimbabwe';")
    end_time = time.time()
    avg_raw = (end_time - start_time) / 1000 * 1000 # ms
    print(f"   Seq Scan Avg Time: {avg_raw:.4f} ms")

    # 3. Optimization: Create Index
    print("\n2. Creating Index on 'name'...")
    cur.execute("CREATE INDEX idx_countries_name ON countries(name);")
    
    # Force Postgres to use index for finding this one row (hint for small tables)
    cur.execute("SET enable_seqscan = OFF;") 

    # 4. After Optimization
    print("\n3. Running Optimized Search (1000 times)...")
    start_time = time.time()
    for _ in range(1000):
        cur.execute("SELECT * FROM countries WHERE name = 'Zimbabwe';")
    end_time = time.time()
    avg_idx = (end_time - start_time) / 1000 * 1000 # ms
    print(f"   Index Scan Avg Time: {avg_idx:.4f} ms")

    # Result
    improvement = avg_raw / avg_idx
    print(f"\n🚀 Speed Improvement: {improvement:.1f}x Faster")
    
    conn.close()

if __name__ == "__main__":
    benchmark_countries()
