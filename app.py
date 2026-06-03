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
    # Make sure we read capacity as an integer number
    provided_capacity = client_data.get("max_capacity_kg")
    chosen_destination = client_data.get("destination", "").lower()
    
    # 1. NEW DATA FIELD: Read the incoming cargo weight from the client payload
    cargo_weight = client_data.get("cargo_weight")
    
    # Validate that the client sent all necessary data fields
    if not provided_plate or not provided_capacity or not chosen_destination or cargo_weight is None:
        return jsonify({"status": "ERROR", "message": "Missing required data fields"}), 400

    # Instantiate our Truck object from models.py
    new_truck = Truck(plate_id=provided_plate, max_capacity_kg=int(provided_capacity))
    
    # 2. Check if destination exists in our system
    if chosen_destination in ROUTES_DATABASE:
        distance = ROUTES_DATABASE[chosen_destination]
        time = distance / 80
        
        # 3. CRITICAL BUSINESS RULE: Is the truck overloaded?
        if int(cargo_weight) > new_truck.max_capacity_kg:
            return jsonify({
                "status": "REJECTED",
                "message": f"CRITICAL: Truck {new_truck.plate_id} cannot clear dispatch. Cargo weight ({cargo_weight} kg) exceeds maximum truck capacity ({new_truck.max_capacity_kg} kg)!"
            }), 422 # 422 is the perfect HTTP code for semantic business errors
            
        # If it passes validation, prepare the database record
        response_details = {
            "truck_id": new_truck.plate_id,
            "max_capacity_kg": new_truck.max_capacity_kg,
            "cargo_weight_kg": int(cargo_weight),
            "destination": chosen_destination.capitalize(),
            "distance_km": distance,
            "estimated_time_hours": time
        }
        
        # Save to our clean JSON database array
        try:
            with open(LOG_FILE_NAME, "r") as log_file:
                dispatches_list = json.load(log_file)
        except (FileNotFoundError, json.JSONDecodeError):
            dispatches_list = []
            
        dispatches_list.append(response_details)
        
        with open(LOG_FILE_NAME, "w") as log_file:
            json.dump(dispatches_list, log_file, indent=4)
        
        return jsonify({
            "status": "SUCCESS",
            "message": f"Custom dispatch confirmed for Truck {new_truck.plate_id} and logged cleanly!",
            "details": response_details
        }), 201
    else:
        return jsonify({"status": "REJECTED", "message": "Destination not serviced."}), 404
if __name__ == "__main__":
    app.run(debug=True, port=5000)