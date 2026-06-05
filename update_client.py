import requests
import json

# Target the specific dispatch record ID 3 via the URL path
UPDATE_URL = "http://127.0.0.1:5000/dispatch/3"

payload = {
    "cargo_weight": 4800 # Changing it from 4500 to 4800 kg
}

secure_headers = {
    "Authorization": "7f9d3c8e4a21b6f5d0e9c7a2b1f4d8e6c3a9f5b7d2e1c8a4f6b0d9e3c7a1f5b2",
    "Content-Type": "application/json"
}

print("Sending secure HTTP PUT update request to database...")
response = requests.put(UPDATE_URL, json=payload, headers=secure_headers)

print(f"Server Response Code: {response.status_code}")
print("Server Response JSON Data:")
print(json.dumps(response.json(), indent=2))