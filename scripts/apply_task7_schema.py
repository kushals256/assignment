import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv("DATABASE_URL")

def apply_task7_schema():
    print("--- Applying Task 7 Schema ---")
    try:
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()
        
        # Apply Schema
        with open('sql/task7_schema.sql', 'r') as f:
            cur.execute(f.read())
            print("Schema Applied.")
            
        # Apply Procedures
        with open('sql/task7_proc.sql', 'r') as f:
            cur.execute(f.read())
            print("Procedures Applied.")
            
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    apply_task7_schema()
