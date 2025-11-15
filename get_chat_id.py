# get_chat_id.py
"""
Telegram Chat ID Finder
Run this to get your Telegram chat ID for the .env file
"""
import requests
import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("📱 Telegram Chat ID Finder")
print("=" * 60)

# Get bot token from .env
token = os.getenv("TELEGRAM_BOT_TOKEN")

if not token:
    print("\n❌ ERROR: TELEGRAM_BOT_TOKEN not found in .env file")
    print("\n📋 To get a bot token:")
    print("1. Open Telegram and search for '@BotFather'")
    print("2. Send the command: /newbot")
    print("3. Follow the instructions to create your bot")
    print("4. Copy the token (looks like: 123456789:ABCdef...)")
    print("5. Add it to .env file: TELEGRAM_BOT_TOKEN=your_token")
    print("\n")
    exit(1)

print(f"\n✅ Found bot token in .env")
print("\n📌 INSTRUCTIONS:")
print("1. Open Telegram on your phone/computer")
print("2. Search for your bot (the name you gave it)")
print("3. Send ANY message to your bot (e.g., 'Hello')")
print("4. Come back here and press ENTER")
print("\n")

input("Press ENTER after sending a message to your bot...")

print("\n🔍 Fetching updates from Telegram...")

try:
    # Get updates from Telegram
    response = requests.get(f"https://api.telegram.org/bot{token}/getUpdates")
    data = response.json()
    
    if not data.get("ok"):
        print(f"\n❌ ERROR: {data.get('description', 'Unknown error')}")
        print("\nPossible issues:")
        print("- Invalid bot token")
        print("- Bot token is incorrect")
        exit(1)
    
    results = data.get("result", [])
    
    if not results:
        print("\n❌ No messages found!")
        print("\n📌 Make sure you:")
        print("1. Sent a message to your bot (not to BotFather)")
        print("2. The message was recent (last few minutes)")
        print("\nTry again:")
        print("- Send another message to your bot")
        print("- Run this script again")
        exit(1)
    
    # Extract chat IDs
    print("\n" + "=" * 60)
    print("✅ SUCCESS! Found chat ID(s)")
    print("=" * 60)
    
    found_ids = set()
    for update in results:
        if "message" in update and "chat" in update["message"]:
            chat_id = update["message"]["chat"]["id"]
            chat_type = update["message"]["chat"]["type"]
            
            if "first_name" in update["message"]["chat"]:
                name = update["message"]["chat"]["first_name"]
            else:
                name = update["message"]["chat"].get("title", "Unknown")
            
            found_ids.add(chat_id)
            print(f"\n📱 Chat ID: {chat_id}")
            print(f"   Type: {chat_type}")
            print(f"   Name: {name}")
    
    if len(found_ids) == 1:
        chat_id = list(found_ids)[0]
        print("\n" + "=" * 60)
        print("📋 Add this to your .env file:")
        print("=" * 60)
        print(f"TELEGRAM_CHAT_ID={chat_id}")
        print("\n")
    else:
        print("\n📌 Multiple chats found. Use the one where you sent the message.")
        print("\n")

except requests.exceptions.RequestException as e:
    print(f"\n❌ Network error: {e}")
    print("\nCheck your internet connection and try again.")
    exit(1)
except Exception as e:
    print(f"\n❌ Unexpected error: {e}")
    exit(1)
