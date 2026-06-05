import requests
import json

API_URL = "http://127.0.0.1:5000/dispatch"

payload = {
    "plate_id": "OVERLOAD-101",
    "max_capacity_kg": 5000,
    "cargo_weight": 2400,
    "destination": "Paris"
}

# Define our secure dictionary packet to append to the network request header metadata
secure_headers = {
    "Authorization": "7f9d3c8e4a21b6f5d0e9c7a2b1f4d8e6c3a9f5b7d2e1c8a4f6b0d9e3c7a1f5b2",
    "Content-Type": "application/json"
}

print("Sending secure dispatch data to the API server...")

# Send the request including our new headers packet!
response = requests.post(API_URL, json=payload, headers=secure_headers)
import requests
import json

API_URL = "http://127.0.0.1:5000/dispatch"

payload = {
    "plate_id": "OVERLOAD-101",
    "max_capacity_kg": 5000,
    "cargo_weight": 2400,
    "destination": "Brussels"
}

# Define our secure dictionary packet to append to the network request header metadata
secure_headers = {
    "Authorization": "7f9d3c8e4a21b6f5d0e9c7a2b1f4d8e6c3a9f5b7d2e1c8a4f6b0d9e3c7a1f5b2",
    "Content-Type": "application/json"
}

print("Sending secure dispatch data to the API server...")

# Send the request including our new headers packet!
response = requests.post(API_URL, json=payload, headers=secure_headers)

print(f"Server Response Code: {response.status_code}")
print("Server Response JSON Data:")
try:
    print(json.dumps(response.json(), indent=2))
except Exception:
    print(response.text)
print(f"Server Response Code: {response.status_code}")
print("Server Response JSON Data:")
try:
    print(json.dumps(response.json(), indent=2))
except Exception:
    print(response.text)