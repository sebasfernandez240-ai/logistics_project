# 1. Notice we added 'request' to our Flask imports here
from flask import Flask, jsonify, request
from models import Truck

app = Flask(__name__)

ROUTES_DATABASE = {
    "paris": 450,
    "berlin": 1100,
    "madrid": 1700,
    "brussels": 320
}

@app.route('/route/<city>', methods=['GET'])
def get_logistics_route(city):
    city_lower = city.lower()
    if city_lower in ROUTES_DATABASE:
        distance = ROUTES_DATABASE[city_lower]
        speed = 80
        time = distance / speed
        mock_truck = Truck(plate_id="API-TRUCK", max_capacity_kg=4000)
        
        return jsonify({
            "status": "APPROVED",
            "truck_plate": mock_truck.plate_id,
            "destination": city.capitalize(),
            "distance_km": distance,
            "travel_time_hours": time
        }), 200
    else:
        return jsonify({"status": "DENIED", "message": f"No routing data available for {city}"}), 404


# 2. NEW ENDPOINT: This route accepts POST requests to create a dispatch
@app.route('/dispatch', methods=['POST'])
def create_dispatch():
    # Capture the JSON data sent by the client
    client_data = request.get_json()
    
    # Extract values from the incoming JSON packet
    provided_plate = client_data.get("plate_id")
    provided_capacity = client_data.get("max_capacity_kg")
    chosen_destination = client_data.get("destination", "").lower()
    
    # Ensure all required fields were sent
    if not provided_plate or not provided_capacity or not chosen_destination:
        return jsonify({"status": "ERROR", "message": "Missing required data fields"}), 400

    # Instantiate a dynamic Truck object using our models module
    new_truck = Truck(plate_id=provided_plate, max_capacity_kg=provided_capacity)
    
    if chosen_destination in ROUTES_DATABASE:
        distance = ROUTES_DATABASE[chosen_destination]
        time = distance / 80
        
        return jsonify({
            "status": "SUCCESS",
            "message": f"Custom dispatch confirmed for Truck {new_truck.plate_id}!",
            "details": {
                "truck_capacity_kg": new_truck.max_capacity_kg,
                "destination": chosen_destination.capitalize(),
                "travel_time_hours": time
            }
        }), 201 # 201 means HTTP Created status
    else:
        return jsonify({"status": "REJECTED", "message": "Destination not serviced."}), 422


if __name__ == "__main__":
    app.run(debug=True, port=5000)