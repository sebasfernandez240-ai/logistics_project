import requests

# The URL address pointing to your active Flask API server
API_URL = "http://127.0.0.1:5000/dispatch"

# The structured data packet we want to send over the network
payload = {
    "plate_id": "AUTO-777",
    "max_capacity_kg": 12000,
    "destination": "Brussels"
}

print("Sending dispatch data to the API server...")

# Send the HTTP POST request with our JSON data payload
response = requests.post(API_URL, json=payload)

print(f"Server Response Code: {response.status_code}")
print("Server Response JSON Data:")
print(response.json())