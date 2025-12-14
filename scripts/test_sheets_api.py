import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SERVICE_ACCOUNT_FILE = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')

def test_sheets_connection():
    if not SERVICE_ACCOUNT_FILE or not os.path.exists(SERVICE_ACCOUNT_FILE):
        print(f"Error: Credentials file not found at {SERVICE_ACCOUNT_FILE}")
        return

    try:
        creds = service_account.Credentials.from_service_account_file(
            SERVICE_ACCOUNT_FILE, scopes=SCOPES)
        
        service = build('sheets', 'v4', credentials=creds)
        
        # Just check if we can build the service object successfully
        # Ideally we'd try to read a sheet, but we don't have one yet.
        # We can try to create a spreadsheet to verify full access, 
        # but for now, just service creation is a good sign.
        print("Google Sheets API Service created successfully.")
        
        # Optionally, try to create a temp sheet to prove write access
        # spreadsheet = {
        #     'properties': {
        #         'title': 'Test Sheet'
        #     }
        # }
        # spreadsheet = service.spreadsheets().create(body=spreadsheet, fields='spreadsheetId').execute()
        # print(f"Created test spreadsheet with ID: {spreadsheet.get('spreadsheetId')}")
        
    except Exception as e:
        print(f"Google Sheets API Connection failed: {e}")

if __name__ == "__main__":
    test_sheets_connection()
