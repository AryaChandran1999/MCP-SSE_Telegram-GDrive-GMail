# mcp_servers/gdrive_server.py
"""Google Sheets MCP Server (SSE Transport)"""
from mcp.server.fastmcp import FastMCP
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import os
from dotenv import load_dotenv
import logging
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP("gdrive-mcp")


def get_sheets_service():
    """Authenticate and return Google Sheets API service"""
    creds = None
    SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive.file'
]
    token_path = "credentials/sheets_token.json"
    creds_path = "credentials/sheets_credentials.json"
    
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(token_path, 'w') as token:
            token.write(creds.to_json())
    
    return build('sheets', 'v4', credentials=creds)

@mcp.tool()
def create_sheet(title: str, contents: str) -> dict:
    """Create a Google Sheet with data."""
    logger.info(f"📊 Tool called: create_sheet")
    
    try:
        service = get_sheets_service()
        
        # Parse standings data
        rows = [["Data"]]
        rows.append([])  # Empty row
        
        lines = contents.strip().split('\n')
        for line in lines[:20]:
            if line.strip():
                rows.append([line.strip()])
        
        # Create spreadsheet
        spreadsheet = {
            'properties': {'title': title},
            'sheets': [{'properties': {'title': 'Telegram Data'}}]
        }
        
        sheet = service.spreadsheets().create(body=spreadsheet).execute()
        sheet_id = sheet['spreadsheetId']
        
        # Update with data
        service.spreadsheets().values().update(
            spreadsheetId=sheet_id,
            range='A1',
            valueInputOption='RAW',
            body={'values': rows}
        ).execute()
        
        # Make publicly viewable
        drive_service = build('drive', 'v3', credentials=service._http.credentials)
        drive_service.permissions().create(
            fileId=sheet_id,
            body={'type': 'anyone', 'role': 'reader'}
        ).execute()
        
        sheet_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit"
        
        logger.info(f"✅ Sheet created: {sheet_url}")
        
        return {
            "status": "success",
            "sheet_id": sheet_id,
            "url": sheet_url
        }
        
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        return {"status": "error", "message": str(e)}

# if __name__ == "__main__":
#     logger.info("🚀 Starting Google Sheets MCP Server (SSE)...")
#     mcp.run(transport="sse")

if __name__ == "__main__":
    logger.info("🚀 Starting Google Sheets MCP Server (SSE)...")
    
    # CRITICAL: Set port BEFORE running
    mcp.settings.port = 8083
    # service = get_sheets_service()
    print("Sheets service initialized (OAuth flow should appear if needed).")
    mcp.run(transport="sse")
