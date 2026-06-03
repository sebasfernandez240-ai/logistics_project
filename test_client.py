import requests

API_URL = "http://127.0.0.1:5000/dispatch"

# We are creating a truck that can hold 5000kg, but loading 7500kg into it!
payload = {
    "plate_id": "OVERLOAD-99",
    "max_capacity_kg": 5000,
    "cargo_weight": 4900,
    "destination": "Madrid"
}

print("Sending dispatch data to the API server...")
response = requests.post(API_URL, json=payload)

print(f"Server Response Code: {response.status_code}")
print("Server Response JSON Data:")
print(response.json())