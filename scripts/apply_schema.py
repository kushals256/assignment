import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DB_URL = os.getenv("DATABASE_URL")

def apply_schema():
    if not DB_URL:
        print("Error: DATABASE_URL not set.")
        return

    try:
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()
        
        # 1. Read and Apply Schema
        print("Applying Schema...")
        with open('sql/schema.sql', 'r') as f:
            schema_sql = f.read()
            cur.execute(schema_sql)
            
        # 2. Read and Apply Seeds
        print("Seeding Data...")
        with open('sql/seed.sql', 'r') as f:
            seed_sql = f.read()
            cur.execute(seed_sql)
            
        conn.commit()
        print("Success: Schema and Seeds applied to NeonDB.")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"Database Error: {e}")
        if conn:
            conn.rollback()

if __name__ == "__main__":
    apply_schema()
