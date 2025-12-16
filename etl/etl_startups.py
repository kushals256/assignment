import os
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from google.oauth2 import service_account
from googleapiclient.discovery import build
from dotenv import load_dotenv
import logging
from datetime import datetime

# Setup Logging
logging.basicConfig(
    filename='logs/etl_startups.log',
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
SPREADSHEET_ID = '1I9G1FqrW3O9f-YSSV1qmLSp2rudxqt4NLTy7lMs_Z4g' # The NEW sheet
RANGE_NAME = '2015-top-100-analytics-startups!A:F' # Adjust range if needed
DB_URL = os.getenv("DATABASE_URL")

def parse_funding(value):
    """Parses '$1.4B' or '$258.5M' into plain integers."""
    if not value or pd.isna(value):
        return 0
    
    clean_val = str(value).replace('$', '').replace(',', '')
    multiplier = 1
    
    if 'B' in clean_val:
        multiplier = 1_000_000_000
        clean_val = clean_val.replace('B', '')
    elif 'M' in clean_val:
        multiplier = 1_000_000
        clean_val = clean_val.replace('M', '')
    elif 'k' in clean_val:
        multiplier = 1_000
        clean_val = clean_val.replace('k', '')
        
    try:
        return int(float(clean_val) * multiplier)
    except ValueError:
        return 0

def extract_data():
    """Extracts raw data from Google Sheets."""
    logging.info("Starting Extraction (Startups)...")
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
    """Cleans and Normalizes the dataframe."""
    logging.info("Starting Transformation...")

    # 1. Clean Funding
    df['Total Funding'] = df['Total Funding'].apply(parse_funding)
    
    # 2. Clean Dates
    df['Last Funding'] = pd.to_datetime(df['Last Funding'], errors='coerce')
    
    # 3. Clean Scores
    df['Growth Score'] = pd.to_numeric(df['Growth Score'], errors='coerce').fillna(0).astype(int)

    # 4. Prepare Dimensions (Normalization)
    unique_locations = df['Location'].dropna().unique()
    unique_stages = df['Stage'].dropna().unique()
    
    logging.info(f"Identified {len(unique_locations)} locations and {len(unique_stages)} stages.")
    return df, unique_locations, unique_stages

def load_data(df, locations, stages):
    """Loads data into Normalized Tables."""
    logging.info("Starting Load Process...")
    conn = None
    try:
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()
        
        # 1. Load Locations (Lookup)
        logging.info("Loading Locations...")
        loc_map = {} # Cache for ID lookup
        for loc in locations:
            cur.execute(
                "INSERT INTO locations (location_name) VALUES (%s) ON CONFLICT (location_name) DO UPDATE SET location_name=EXCLUDED.location_name RETURNING location_id",
                (loc,)
            )
            loc_id = cur.fetchone()[0]
            loc_map[loc] = loc_id
            
        # 2. Load Stages (Lookup)
        logging.info("Loading Stages...")
        stage_map = {}
        for stage in stages:
            cur.execute(
                "INSERT INTO stages (stage_name) VALUES (%s) ON CONFLICT (stage_name) DO UPDATE SET stage_name=EXCLUDED.stage_name RETURNING stage_id",
                (stage,)
            )
            s_id = cur.fetchone()[0]
            stage_map[stage] = s_id
            
        # 3. Load Startups (Fact)
        logging.info("Loading Startups...")
        startups_data = []
        for _, row in df.iterrows():
            loc_id = loc_map.get(row['Location'])
            s_id = stage_map.get(row['Stage'])
            
            startups_data.append((
                row['Name'],
                row['Growth Score'],
                row['Total Funding'],
                row['Last Funding'],
                loc_id,
                s_id
            ))
            
        startups_query = """
            INSERT INTO startups (name, growth_score, total_funding_usd, last_funding_date, location_id, stage_id)
            VALUES %s
            ON CONFLICT (name) DO UPDATE SET
                growth_score = EXCLUDED.growth_score,
                total_funding_usd = EXCLUDED.total_funding_usd;
        """
        execute_values(cur, startups_query, startups_data)
        
        # 4. Refresh Materialized View
        logging.info("Refreshing Materialized View...")
        cur.execute("CALL refresh_startups_mv();")
        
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
        df_clean, locs, stgs = transform_data(df)
        load_data(df_clean, locs, stgs)
