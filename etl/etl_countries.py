import os
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from google.oauth2 import service_account
from googleapiclient.discovery import build
from dotenv import load_dotenv
import logging

# Setup Logging
logging.basicConfig(
    filename='logs/etl_countries.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
console = logging.StreamHandler()
console.setLevel(logging.INFO)
logging.getLogger('').addHandler(console)

load_dotenv()

# Configuration
SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']
CREDENTIALS_FILE = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
SPREADSHEET_ID = '1w0OGEXZcLr4e-2n1hepRAhEtxlRKa_4LIM_ux2lYiFk'
RANGE_NAME = 'countries!A:D' # Columns A to D
DB_URL = os.getenv("DATABASE_URL")

def extract_data():
    """Extracts raw data from Google Sheets."""
    logging.info("Starting Extraction (Countries)...")
    try:
        creds = service_account.Credentials.from_service_account_file(
            CREDENTIALS_FILE, scopes=SCOPES)
        service = build('sheets', 'v4', credentials=creds)
        
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME).execute()
        values = result.get('values', [])
        
        if not values:
            logging.warning("No data found.")
            return None
            
        header = values[0]
        data = values[1:]
        
        df = pd.DataFrame(data, columns=header)
        logging.info(f"Extracted {len(df)} rows.")
        return df
        
    except Exception as e:
        logging.error(f"Extraction Failed: {e}")
        return None

def transform_data(df):
    """Cleans the dataframe."""
    logging.info("Starting Transformation...")
    
    # Rename columns to match DB
    # Sheet: country, latitude, longitude, name
    # DB: country_code, latitude, longitude, name
    df = df.rename(columns={'country': 'country_code'})
    
    # Convert lat/lon to numeric
    df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
    df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')
    
    return df

def load_data(df):
    """Loads data into DB."""
    logging.info("Starting Load Process...")
    conn = None
    try:
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()
        
        data_tuples = []
        for _, row in df.iterrows():
            if row['country_code']: # Ensure PK exists
                data_tuples.append((
                    row['country_code'][:2], # Ensure max 2 chars
                    row['name'],
                    row['latitude'],
                    row['longitude']
                ))
        
        query = """
            INSERT INTO countries (country_code, name, latitude, longitude)
            VALUES %s
            ON CONFLICT (country_code) DO UPDATE SET
                name = EXCLUDED.name,
                latitude = EXCLUDED.latitude,
                longitude = EXCLUDED.longitude;
        """
        
        execute_values(cur, query, data_tuples)
        conn.commit()
        logging.info("Load Complete!")
        
    except Exception as e:
        logging.error(f"Load Failed: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    df = extract_data()
    if df is not None:
        df_clean = transform_data(df)
        load_data(df_clean)
