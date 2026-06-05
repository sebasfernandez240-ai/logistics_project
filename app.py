import threading # 1. Import threading module utility at the top
import time      # To help simulate a heavy network database delay
from flask import Flask, jsonify, request
from models import Truck
from database import get_db_connection
from utils import calculate_haversine_distance

app = Flask(__name__)
# System Security Configurations
ADMIN_SECRET_TOKEN = "7f9d3c8e4a21b6f5d0e9c7a2b1f4d8e6c3a9f5b7d2e1c8a4f6b0d9e3c7a1f5b2"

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

# --- GLOBAL SECURITY MIDDLEWARE GATEKEEPER ---
@app.before_request
def enforce_global_security():
    # Allow clients to read history via GET without a token, 
    # but strictly lock down POST mutating actions!
    if request.method in ["POST", "PUT", "DELETE"]:
        client_token = request.headers.get("Authorization")
        
        if not client_token or client_token != ADMIN_SECRET_TOKEN:
            return jsonify({
                "status": "UNAUTHORIZED",
                "message": "CRITICAL security exception: Missing or invalid administrative credentials token."
            }), 401
# ----------------------------------------------

def async_database_logger(truck_id, destination, cargo_weight, distance, travel_time, lat, lon):
    print(f"⚙️ [Background Thread Started] Logging trip for {truck_id} to database...")
    # Simulate an intense database load delay or network latency lag
    #time.sleep(3) 
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        insert_query = """
            INSERT INTO dispatches (truck_plate, destination, cargo_weight_kg, distance_km, travel_time_hours, dest_lat, dest_lon)
            VALUES (%s, %s, %s, %s, %s, %s, %s);
        """
        cursor.execute(insert_query, (truck_id, destination, cargo_weight, distance, travel_time, lat, lon))
        conn.commit()
        cursor.close()
        conn.close()
        print(f"💾 [Background Thread Success] Trip entry for {truck_id} committed securely to PostgreSQL!")
    except Exception as e:
        print(f"❌ [Background Thread Error] Failed to write log: {e}")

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
        target_coords = ROUTES_DATABASE[chosen_destination]
        distance = float(calculate_haversine_distance(48.8566, 2.3522, target_coords["lat"], target_coords["lon"]))
        raw_time = float(distance / 80.0)
        travel_time = round(float(raw_time), 2)
        
        if int(cargo_weight) > new_truck.max_capacity_kg:
            return jsonify({"status": "REJECTED", "message": "CRITICAL: Overloaded!"}), 422
            
        # 3. --- ASYNCHRONOUS THREAD HANDOFF ---
        # Instead of waiting for the database script to finish, we boot up a worker thread!
        worker_thread = threading.Thread(
            target=async_database_logger,
            args=(
                new_truck.plate_id, 
                chosen_destination.capitalize(), 
                int(cargo_weight), 
                distance, 
                travel_time, 
                target_coords["lat"], 
                target_coords["lon"]
            )
        )
        worker_thread.start() # Runs the worker function instantly in the background!
        # --------------------------------------
        
        # Notice we return an immediate success message BEFORE the background thread finishes its sleep!
        return jsonify({
            "status": "ACCEPTED",
            "message": f"Dispatch request for Truck {new_truck.plate_id} accepted for processing in background thread loop.",
            "estimated_travel_time_hours": travel_time
        }), 202 # HTTP status code 202 means Accepted (Processing Pending)
        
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

# --- NEW ENDPOINT: UPDATE CARGO WEIGHT OF A DISPATCH ---
@app.route('/dispatch/<int:dispatch_id>', methods=['PUT'])
def update_dispatch_weight(dispatch_id):
    client_data = request.get_json()
    new_weight = client_data.get("cargo_weight")
    
    if new_weight is None:
        return jsonify({"status": "ERROR", "message": "Missing required 'cargo_weight' field"}), 400
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 1. Fetch the truck plate and its registered max capacity using an INNER JOIN
        query_check = """
            SELECT d.id, t.max_capacity_kg, d.truck_plate 
            FROM dispatches d
            INNER JOIN trucks t ON d.truck_plate = t.plate_id
            WHERE d.id = %s;
        """
        cursor.execute(query_check, (dispatch_id,))
        record = cursor.fetchone()
        
        if record is None:
            cursor.close()
            conn.close()
            return jsonify({"status": "NOT_FOUND", "message": f"Dispatch ID {dispatch_id} does not exist."}), 404
            
        # Extract configurations from our relational query match
        max_capacity = record[1]
        truck_plate = record[2]
        
        # 2. ENFORCE DATA INTEGRITY CONSTRAINT CHECKS!
        if int(new_weight) > max_capacity:
            cursor.close()
            conn.close()
            return jsonify({
                "status": "REJECTED",
                "message": f"CRITICAL modification rejection: New cargo weight ({new_weight} kg) exceeds maximum payload safety constraints for Truck {truck_plate} ({max_capacity} kg)!"
            }), 422 # 422 Unprocessable Entity
            
        # 3. If constraints pass perfectly, proceed with the modification update
        update_query = """
            UPDATE dispatches 
            SET cargo_weight_kg = %s 
            WHERE id = %s;
        """
        cursor.execute(update_query, (int(new_weight), dispatch_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            "status": "UPDATED",
            "message": f"Dispatch record ID {dispatch_id} successfully updated with new cargo weight of {new_weight} kg."
        }), 200
        
    except Exception as e:
        return jsonify({"status": "DATABASE_ERROR", "message": str(e)}), 500

# --- NEW ENDPOINT: PURGE A RECORD (HTTP DELETE) ---
@app.route('/dispatch/<int:dispatch_id>', methods=['DELETE'])
def delete_dispatch_record(dispatch_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 1. Verify existence before attempting deletion execution
        cursor.execute("SELECT id FROM dispatches WHERE id = %s;", (dispatch_id,))
        if cursor.fetchone() is None:
            cursor.close()
            conn.close()
            return jsonify({"status": "NOT_FOUND", "message": f"Dispatch record ID {dispatch_id} does not exist inside active registry tables."}), 404
            
        # 2. Execute target row purge command
        cursor.execute("DELETE FROM dispatches WHERE id = %s;", (dispatch_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            "status": "DELETED",
            "message": f"Dispatch record ID {dispatch_id} has been permanently removed from PostgreSQL enterprise storage layers."
        }), 200
        
    except Exception as e:
        return jsonify({"status": "DATABASE_ERROR", "message": str(e)}), 500



if __name__ == "__main__":
    app.run(debug=True, port=5000)