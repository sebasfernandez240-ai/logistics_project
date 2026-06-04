import requests

# Pointing to our new GET history endpoint
HISTORY_URL = "http://127.0.0.1:5000/dispatches"

print("Fetching active logistics history from PostgreSQL...")
response = requests.get(HISTORY_URL)

print(f"Server Response Code: {response.status_code}")
print("Active Dispatches Database Logs:")
# Use indent=2 formatting to print out the list cleanly in the console
import json
print(json.dumps(response.json(), indent=2))