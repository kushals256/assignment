import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']
CREDENTIALS_FILE = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
NEW_SPREADSHEET_ID = '1I9G1FqrW3O9f-YSSV1qmLSp2rudxqt4NLTy7lMs_Z4g' 

def list_sheet_tabs():
    try:
        creds = service_account.Credentials.from_service_account_file(
            CREDENTIALS_FILE, scopes=SCOPES)
        service = build('sheets', 'v4', credentials=creds)
        
        # Fetch spreadsheet metadata
        sheet_metadata = service.spreadsheets().get(spreadsheetId=NEW_SPREADSHEET_ID).execute()
        sheets = sheet_metadata.get('sheets', '')
        
        print(f"Spreadsheet Title: {sheet_metadata.get('properties', {}).get('title')}")
        print("Tabs Found:")
        for sheet in sheets:
            title = sheet.get("properties", {}).get("title")
            print(f"- {title}")
            
    except Exception as e:
        print(f"Error accessing sheet: {e}")
        print("Possible Cause: The sheet is not shared with the Service Account email.")
        print("Action: Please share the sheet with: test-789@project-851733c5-7132-463d-bf8.iam.gserviceaccount.com")

if __name__ == "__main__":
    list_sheet_tabs()
