# setup_google_auth.py
"""
First-time Google OAuth Setup Script
Run this ONCE to generate token.json for Gmail and Google Sheets access
"""
from google_auth_oauthlib.flow import InstalledAppFlow
import os
from dotenv import load_dotenv

load_dotenv()

# Scopes define what APIs we need access to
SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',           # Send emails
    'https://www.googleapis.com/auth/spreadsheets',         # Create/edit sheets
    'https://www.googleapis.com/auth/drive.file'            # Access Drive files
]

# Get paths from .env
creds_path = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials/credentials.json")
token_path = os.getenv("GOOGLE_TOKEN_PATH", "credentials/token.json")

print("=" * 60)
print("🔐 Google OAuth Setup Script")
print("=" * 60)

# Check if credentials.json exists
if not os.path.exists(creds_path):
    print(f"\n❌ ERROR: {creds_path} not found!")
    print("\n📋 To get credentials.json:")
    print("1. Go to https://console.cloud.google.com/")
    print("2. Create a new project (or select existing)")
    print("3. Enable these APIs:")
    print("   - Gmail API")
    print("   - Google Sheets API")
    print("   - Google Drive API")
    print("4. Go to 'Credentials' → 'Create Credentials' → 'OAuth client ID'")
    print("5. Select 'Desktop app' as application type")
    print("6. Download the JSON file")
    print("7. Save it as 'credentials/credentials.json'")
    print("\n")
    exit(1)

print(f"\n✅ Found credentials file: {creds_path}")
print("\n🔐 Starting OAuth flow...")
print("📌 A browser window will open for you to authorize the app")
print("📌 Sign in with your Google account and grant permissions")

try:
    # Start OAuth flow
    flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
    creds = flow.run_local_server(port=0)
    
    # Save token for future use
    os.makedirs(os.path.dirname(token_path), exist_ok=True)
    with open(token_path, 'w') as token:
        token.write(creds.to_json())
    
    print("\n" + "=" * 60)
    print("✅ SUCCESS! Authentication complete")
    print("=" * 60)
    print(f"📄 Token saved to: {token_path}")
    print("\n📌 You can now run your agent!")
    print("📌 This token will be used automatically by Gmail and Sheets servers")
    print("\n")

except Exception as e:
    print(f"\n❌ ERROR: {e}")
    print("\nIf you see 'redirect_uri_mismatch', make sure:")
    print("- You selected 'Desktop app' (not Web application)")
    print("- Try deleting credentials.json and downloading it again")
    exit(1)
