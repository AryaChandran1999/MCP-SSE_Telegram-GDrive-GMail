import json
with open("credentials/gmail_token.json") as f:
    token = json.load(f)
print(token.get("scopes"))

with open("credentials/sheets_token.json") as f:
    print(json.load(f)['scopes'])
