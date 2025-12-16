import os
import pandas as pd
from google.oauth2 import service_account
from googleapiclient.discovery import build
from dotenv import load_dotenv
import io

load_dotenv()

# Configuration
SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']
SERVICE_ACCOUNT_FILE = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
SPREADSHEET_ID = '1ABSea6uO4ynL0FuZNz6mQ6V_E1r8QIG4Cuh4cnXqduw' # Titanic Sheet
RANGE_NAME = 'titanic!A:Z' # Correct sheet name

def get_sheet_data():
    """Fetches data from Google Sheets and returns a Pandas DataFrame."""
    try:
        creds = service_account.Credentials.from_service_account_file(
            SERVICE_ACCOUNT_FILE, scopes=SCOPES)
        service = build('sheets', 'v4', credentials=creds)

        # Call the Sheets API
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=SPREADSHEET_ID,
                                    range=RANGE_NAME).execute()
        values = result.get('values', [])

        if not values:
            print('No data found.')
            return None

        # Convert to DataFrame
        # Assumption: First row is header
        df = pd.DataFrame(values[1:], columns=values[0])
        return df

    except Exception as e:
        print(f"Error fetching data: {e}")
        # Fallback to verify if range is issue, try getting sheet metadata
        try:
             creds = service_account.Credentials.from_service_account_file(
                SERVICE_ACCOUNT_FILE, scopes=SCOPES)
             service = build('sheets', 'v4', credentials=creds)
             meta = service.spreadsheets().get(spreadsheetId=SPREADSHEET_ID).execute()
             print("Available Sheets:", [s['properties']['title'] for s in meta['sheets']])
        except Exception as meta_e:
            print(f"Could not even get metadata: {meta_e}")
        return None

def audit_dataframe(df):
    """Performs data quality analysis on the DataFrame."""
    if df is None:
        return

    print(f"--- Data Audit Report ---")
    print(f"Total Rows: {len(df)}")
    print(f"Total Columns: {len(df.columns)}")
    print(f"Columns: {list(df.columns)}")
    
    # 1. Missing Values
    print("\n[Missing Values]")
    # Replace empty strings with None for accurate counting
    df_clean = df.replace(r'^\s*$', None, regex=True)
    missing = df_clean.isnull().sum()
    print(missing[missing > 0])
    
    # 2. Duplicates
    print("\n[Duplicates]")
    duplicates = df_clean.duplicated().sum()
    print(f"Duplicate Rows: {duplicates}")
    
    # Check for duplicate IDs if 'PassengerId' exists
    if 'PassengerId' in df_clean.columns:
        dup_ids = df_clean['PassengerId'].duplicated().sum()
        print(f"Duplicate PassengerIds: {dup_ids}")

    # 3. Data Types & Cardinality
    print("\n[Column Analysis]")
    for col in df.columns:
        unique_count = df[col].nunique()
        example_vals = df[col].dropna().unique()[:3]
        print(f"- {col}: {unique_count} unique values. Examples: {example_vals}")

    return df_clean

if __name__ == "__main__":
    df = get_sheet_data()
    if df is not None:
        audit_dataframe(df)
