from flask import Flask, jsonify, request
from models import Truck
from database import get_db_connection
import psycopg2
from utils import calculate_haversine_distance

app = Flask(__name__)

HUB_LAT = 48.8566
HUB_LON = 2.3522

# Updated database storing geographic coordinate locations instead of fixed distances
ROUTES_DATABASE = {
    "paris": {"lat": 48.8566, "lon": 2.3522},
    "berlin": {"lat": 52.5200, "lon": 13.4050},
    "madrid": {"lat": 40.4168, "lon": -3.7038},
    "brussels": {"lat": 50.8503, "lon": 4.3517},
    "rome": {"lat": 41.9028, "lon": 12.4964} # We added a new city easily!
}

# --- AUTOMATIC TABLE INITIALIZATION ---
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Create the dispatches table if it doesn't exist yet
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dispatches (
            id SERIAL PRIMARY KEY,
            truck_plate VARCHAR(50) NOT NULL,
            destination VARCHAR(100) NOT NULL,
            cargo_weight_kg INTEGER NOT NULL,
            distance_km INTEGER NOT NULL,
            travel_time_hours NUMERIC(5,2) NOT NULL
        );
    """)
    conn.commit()
    cursor.close()
    conn.close()

init_db() # Run table creation when server starts
# --------------------------------------

@app.route('/dispatch', methods=['POST'])
def create_dispatch():
    client_data = request.get_json()
    
    provided_plate = client_data.get("plate_id")
    provided_capacity = client_data.get("max_capacity_kg")
    chosen_destination = client_data.get("destination", "").lower()
    cargo_weight = client_data.get("cargo_weight")
    
    if not provided_plate or provided_capacity is None or not chosen_destination or cargo_weight is None:
        return jsonify({"status": "ERROR", "message": "Missing required data fields"}), 400

    new_truck = Truck(plate_id=provided_plate, max_capacity_kg=int(provided_capacity))
    
    if chosen_destination in ROUTES_DATABASE:
       # Grab target city coordinates
        target_coords = ROUTES_DATABASE[chosen_destination]
        
        # DYNAMICALLY COMPUTE DISTANCE FROM OUR HUB IN PARIS!
        distance = calculate_haversine_distance(
            HUB_LAT, HUB_LON, 
            target_coords["lat"], target_coords["lon"]
        )
        
        time = round(distance / 80, 2)
        
        if int(cargo_weight) > new_truck.max_capacity_kg:
            return jsonify({
                "status": "REJECTED",
                "message": f"CRITICAL: Overloaded!"
            }), 422
            
        # --- NEW POSTGRESQL INSERTION LAYER ---
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            insert_query = """
                INSERT INTO dispatches (truck_plate, destination, cargo_weight_kg, distance_km, travel_time_hours, dest_lat, dest_lon)
                VALUES (%s, %s, %s, %s, %s, %s, %s);
            """
            cursor.execute(insert_query, (
                new_truck.plate_id, 
                chosen_destination.capitalize(), 
                int(cargo_weight), 
                distance, # Storing our calculated distance!
                time,
                target_coords["lat"], # New coordinate tracking
                target_coords["lon"]
            ))
            
            # Commit the transaction permanently to the database file structure
            conn.commit()
            cursor.close()
            conn.close()
            
        except Exception as e:
            return jsonify({"status": "DATABASE_ERROR", "message": str(e)}), 500
        # --------------------------------------
        
        return jsonify({
            "status": "SUCCESS",
            "message": f"Dispatch confirmed for Truck {new_truck.plate_id} and saved permanently to PostgreSQL!",
            "details": {
                "destination": chosen_destination.capitalize(),
                "travel_time_hours": time
            }
        }), 201
    else:
        return jsonify({"status": "REJECTED", "message": "Destination not serviced."}), 404
    

@app.route('/dispatches', methods=['GET'])
def get_all_dispatches():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT 
                d.id, 
                d.truck_plate, 
                t.max_capacity_kg, 
                d.destination, 
                d.cargo_weight_kg, 
                d.distance_km,
                d.travel_time_hours,
                d.dest_lat,
                d.dest_lon
            FROM dispatches d
            INNER JOIN trucks t ON d.truck_plate = t.plate_id;
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        
        history = []
        for row in rows:
            history.append({
                "dispatch_id": row[0],
                "truck_plate": row[1],
                "truck_max_capacity_kg": row[2],
                "destination": row[3],
                "cargo_weight_kg": row[4],
                "distance_km": float(row[5]) if row[5] else 0.0,
                "travel_time_hours": float(row[6]),
                "coordinates": {
                    "latitude": float(row[7]) if row[7] else None,
                    "longitude": float(row[8]) if row[8] else None
                }
            })
            
        cursor.close()
        conn.close()
        return jsonify(history), 200
        
    except Exception as e:
        return jsonify({"status": "DATABASE_ERROR", "message": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)