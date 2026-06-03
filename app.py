import json  # 1. Don't forget to import json at the top!
from flask import Flask, jsonify, request
from models import Truck

app = Flask(__name__)

# Config constant for our database file
LOG_FILE_NAME = "dispatch_logs.json"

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


@app.route('/dispatch', methods=['POST'])
def create_dispatch():
    client_data = request.get_json()
    
    provided_plate = client_data.get("plate_id")
    provided_capacity = client_data.get("max_capacity_kg")
    chosen_destination = client_data.get("destination", "").lower()
    
    if not provided_plate or not provided_capacity or not chosen_destination:
        return jsonify({"status": "ERROR", "message": "Missing required data fields"}), 400

    new_truck = Truck(plate_id=provided_plate, max_capacity_kg=provided_capacity)
    
    if chosen_destination in ROUTES_DATABASE:
        distance = ROUTES_DATABASE[chosen_destination]
        time = distance / 80
        
        response_details = {
            "truck_id": new_truck.plate_id,
            "max_capacity_kg": new_truck.max_capacity_kg,
            "destination": chosen_destination.capitalize(),
            "distance_km": distance,
            "estimated_time_hours": time
        }
        
        # --- NEW & IMPROVED ARRAY PERSISTENCE LAYER ---
        # 1. Try to load the existing list of dispatches from the file
        try:
            with open(LOG_FILE_NAME, "r") as log_file:
                dispatches_list = json.load(log_file)
        except (FileNotFoundError, json.JSONDecodeError):
            # If the file doesn't exist yet or is empty, start with an empty list
            dispatches_list = []
            
        # 2. Add our new record to the list
        dispatches_list.append(response_details)
        
        # 3. Save the entire updated list back to the file with pretty formatting
        with open(LOG_FILE_NAME, "w") as log_file:
            # indent=4 makes the file look beautifully spaced and readable
            json.dump(dispatches_list, log_file, indent=4)
        # ----------------------------------------------
        
        return jsonify({
            "status": "SUCCESS",
            "message": f"Custom dispatch confirmed for Truck {new_truck.plate_id} and logged cleanly!",
            "details": response_details
        }), 201
    else:
        return jsonify({"status": "REJECTED", "message": "Destination not serviced."}), 422


if __name__ == "__main__":
    app.run(debug=True, port=5000)