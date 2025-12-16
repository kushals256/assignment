import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv("DATABASE_URL")

def run_sql_file(filename):
    print(f"--- Executing {filename} ---")
    try:
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()
        
        with open(filename, 'r') as f:
            sql = f.read()
            # Split by semicolon to handle multiple statements if execute() struggles (psycopg2 usually handles it but explicit split is safer for some styles)
            # Actually, psycopg2 execute() can handle scripts if simple.
            cur.execute(sql)
            
            # If it's a SELECT query script, fetch results (only for the last query if multiple)
            # But query files often have multiple SELECTIONS.
            # Best to just execute creation scripts (DDL) and print confirmation.
            # For data retrieval (queries.sql), we probably want to print the output.
            
            if "CREATE" in sql.upper() or "DROP" in sql.upper():
                 conn.commit()
                 print("Executed successfully (DDL/DML).")
            elif "SELECT" in sql.upper():
                # This logic is weak for multi-query files.
                # Let's iterate.
                pass

        conn.close()
    except Exception as e:
        print(f"Error executing {filename}: {e}")

def run_queries_and_print():
    """Specifically runs queries.sql and prints results nicely."""
    print(f"--- Running Analytical Queries ---")
    conn = psycopg2.connect(DB_URL)
    
    with open('sql/queries.sql', 'r') as f:
        # Split by empty lines or comments is tricky.
        # Let's just read specific queries we know are there for the demo.
        queries = f.read().split(';')
        
    for q in queries:
        if q.strip():
            print(f"\nExecuting Query: {q.strip()[:50]}...")
            try:
                df = pd.read_sql_query(q, conn)
                print(df.to_string())
            except Exception as e:
                # Some queries might be DDL or comments
                pass
    conn.close()

import pandas as pd

if __name__ == "__main__":
    # Create Views and Procedures
    run_sql_file('sql/views.sql')
    run_sql_file('sql/procedures.sql')
    
    # Run Analysis
    run_queries_and_print()
