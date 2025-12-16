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
    filename='logs/etl.log',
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
SPREADSHEET_ID = '1ABSea6uO4ynL0FuZNz6mQ6V_E1r8QIG4Cuh4cnXqduw'
RANGE_NAME = 'titanic!A:Z' # Ensure this matches your sheet name
DB_URL = os.getenv("DATABASE_URL")

def extract_data():
    """Extracts raw data from Google Sheets."""
    logging.info("Starting Extraction...")
    try:
        creds = service_account.Credentials.from_service_account_file(
            CREDENTIALS_FILE, scopes=SCOPES)
        service = build('sheets', 'v4', credentials=creds)
        
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME).execute()
        values = result.get('values', [])
        
        if not values:
            logging.warning("No data found in sheet.")
            return None
            
        # First row is header
        df = pd.DataFrame(values[1:], columns=values[0])
        logging.info(f"Extracted {len(df)} rows.")
        return df
        
    except Exception as e:
        logging.error(f"Extraction Failed: {e}")
        return None

def transform_data(df):
    """Normalizes and cleans data."""
    logging.info("Starting Transformation...")
    
    # 1. Cleaning
    # Replace empty strings with None
    df = df.replace(r'^\s*$', None, regex=True)
    
    # Fill missing Embarked with 'S'
    df['Embarked'] = df['Embarked'].fillna('S')
    
    # Convert numerical types
    df['PassengerId'] = pd.to_numeric(df['PassengerId'])
    df['Survived'] = pd.to_numeric(df['Survived'])
    df['Pclass'] = pd.to_numeric(df['Pclass'])
    df['Age'] = pd.to_numeric(df['Age'])
    df['SibSp'] = pd.to_numeric(df['SibSp'])
    df['Parch'] = pd.to_numeric(df['Parch'])
    df['Fare'] = pd.to_numeric(df['Fare'])

    # 2. Split into Entities
    
    # --- Passengers ---
    # Assuming PassengerId is unique for a person in this dataset context
    passengers = df[['PassengerId', 'Name', 'Sex', 'Age', 'SibSp', 'Parch']].copy()
    passengers = passengers.rename(columns={
        'PassengerId': 'passenger_id', 'Name': 'name', 'Sex': 'sex', 
        'Age': 'age', 'SibSp': 'siblings_spouses', 'Parch': 'parents_children'
    })
    logging.info(f"Transformed {len(passengers)} passengers.")

    # --- Tickets ---
    # Group by Ticket Number to deduplicate ticket details
    # We take the FIRST occurrence of Pclass, Cabin, Embarked for a ticket
    # We take the MEAN of Fare (or just the first, assuming same)
    tickets = df.groupby('Ticket').agg({
        'Fare': 'mean',
        'Pclass': 'first',
        'Cabin': 'first',
        'Embarked': 'first'
    }).reset_index()
    
    tickets = tickets.rename(columns={
        'Ticket': 'ticket_number', 'Fare': 'fare', 
        'Pclass': 'class_id', 'Cabin': 'cabin', 'Embarked': 'port_id'
    })
    logging.info(f"Transformed {len(tickets)} unique tickets.")

    # --- Bookings ---
    bookings = df[['PassengerId', 'Ticket', 'Survived']].copy()
    bookings = bookings.rename(columns={
        'PassengerId': 'passenger_id', 'Ticket': 'ticket_number', 'Survived': 'is_survived'
    })
    bookings['is_survived'] = bookings['is_survived'].astype(bool)
    logging.info(f"Transformed {len(bookings)} bookings.")

    return passengers, tickets, bookings

def load_data(passengers, tickets, bookings):
    """Loads data into NeonDB."""
    logging.info("Starting Load Process...")
    conn = None
    try:
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()
        
        # 1. Load Passengers
        logging.info("Loading Passengers...")
        ps_query = """
            INSERT INTO passengers (passenger_id, name, sex, age, siblings_spouses, parents_children)
            VALUES %s
            ON CONFLICT (passenger_id) DO UPDATE SET
                name = EXCLUDED.name, age = EXCLUDED.age; -- partial update example
        """
        # Convert DF to list of tuples
        ps_data = [tuple(x) for x in passengers.to_numpy()]
        execute_values(cur, ps_query, ps_data)
        
        # 2. Load Tickets
        logging.info("Loading Tickets...")
        # Note: 'port_id' must exist in 'ports' table. We seeded 'S', 'C', 'Q'.
        # If there are others, this might fail unless we handle it. (Titanic only has these 3 + null filled to S)
        tk_query = """
            INSERT INTO tickets (ticket_number, fare, class_id, cabin, port_id)
            VALUES %s
            ON CONFLICT (ticket_number) DO NOTHING;
        """
        # Ensure NaN fares are converted to None for SQL NULL
        tickets = tickets.where(pd.notnull(tickets), None)
        tk_data = [tuple(x) for x in tickets.to_numpy()]
        execute_values(cur, tk_query, tk_data)

        # 3. Load Bookings
        logging.info("Loading Bookings...")
        bk_query = """
            INSERT INTO bookings (passenger_id, ticket_number, is_survived)
            VALUES %s
            ON CONFLICT (passenger_id, ticket_number) DO NOTHING;
        """
        bk_data = [tuple(x) for x in bookings.to_numpy()]
        execute_values(cur, bk_query, bk_data)
        
        conn.commit()
        logging.info("Load Complete! All data committed to DB.")
        
    except Exception as e:
        logging.error(f"Load Failed: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    raw_df = extract_data()
    if raw_df is not None:
        passengers_df, tickets_df, bookings_df = transform_data(raw_df)
        load_data(passengers_df, tickets_df, bookings_df)
