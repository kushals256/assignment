import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv("DATABASE_URL")

def apply_countries_schema():
    print("--- Applying Countries Schema ---")
    try:
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()
        
        with open('sql/task7_countries.sql', 'r') as f:
            cur.execute(f.read())
            
        conn.commit()
        conn.close()
        print("Schema Applied.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    apply_countries_schema()
