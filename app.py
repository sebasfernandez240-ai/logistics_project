from flask import Flask, jsonify, request
from models import Truck
from database import get_db_connection
import psycopg2

app = Flask(__name__)

ROUTES_DATABASE = {
    "paris": 450,
    "berlin": 1100,
    "madrid": 1700,
    "brussels": 320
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
        distance = ROUTES_DATABASE[chosen_destination]
        time = distance / 80
        
        if int(cargo_weight) > new_truck.max_capacity_kg:
            return jsonify({
                "status": "REJECTED",
                "message": f"CRITICAL: Overloaded!"
            }), 422
            
        # --- NEW POSTGRESQL INSERTION LAYER ---
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Use safe SQL parameters (%s) to prevent SQL Injection hacking vulnerabilities!
            insert_query = """
                INSERT INTO dispatches (truck_plate, destination, cargo_weight_kg, distance_km, travel_time_hours)
                VALUES (%s, %s, %s, %s, %s);
            """
            cursor.execute(insert_query, (
                new_truck.plate_id, 
                chosen_destination.capitalize(), 
                int(cargo_weight), 
                distance, 
                time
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
    

# --- NEW ENDPOINT: FETCH ALL DISPATCHES FROM POSTGRESQL ---
@app.route('/dispatches', methods=['GET'])
def get_all_dispatches():
    try:
        conn = get_db_connection()
        # By using conn.cursor(), psycopg2 reads data as raw tuples (lists).
        # We can extract the column names to send back clean dictionaries.
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, truck_plate, destination, cargo_weight_kg, distance_km, travel_time_hours FROM dispatches;")
        rows = cursor.fetchall()
        
        # Format the database rows into a clean list of JSON-friendly dictionaries
        history = []
        for row in rows:
            history.append({
                "id": row[0],
                "truck_plate": row[1],
                "destination": row[2],
                "cargo_weight_kg": row[3],
                "distance_km": row[4],
                "travel_time_hours": float(row[5]) # Convert Decimal data to standard float
            })
            
        cursor.close()
        conn.close()
        
        # Return the complete database list to the client!
        return jsonify(history), 200
        
    except Exception as e:
        return jsonify({"status": "DATABASE_ERROR", "message": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)