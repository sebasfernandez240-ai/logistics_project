import requests
import json

# Target record row ID 1 for elimination
DELETE_URL = "http://127.0.0.1:5000/dispatch/1"

secure_headers = {
    "Authorization": "7f9d3c8e4a21b6f5d0e9c7a2b1f4d8e6c3a9f5b7d2e1c8a4f6b0d9e3c7a1f5b2"
}

print("Sending secure HTTP DELETE request to database...")
response = requests.delete(DELETE_URL, headers=secure_headers)

print(f"Server Response Code: {response.status_code}")
print("Server Response JSON Data:")
print(json.dumps(response.json(), indent=2))