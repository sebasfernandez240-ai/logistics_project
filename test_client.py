import requests
import json

# The URL address pointing to your active Flask API server
API_URL = "http://127.0.0.1:5000/dispatch"

# The structured data packet including our new business validation fields
payload = {
    "plate_id": "OVERLOAD-100",
    "max_capacity_kg": 5000,
    "cargo_weight": 4800,
    "destination": "Berlin"
}

print("Sending dispatch data to the API server...")

# Send the HTTP POST request with our JSON data payload
response = requests.post(API_URL, json=payload)

print(f"Server Response Code: {response.status_code}")
print("Server Response JSON Data:")

# Using json.dumps to make the terminal printout clean and beautiful
try:
    print(json.dumps(response.json(), indent=2))
except Exception:
    print(response.text)