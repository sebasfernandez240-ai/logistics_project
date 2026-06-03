import json
from models import Truck

# Your brilliant idea: Config variables at the top!
LOG_FILE_NAME = "dispatch_logs.json"

routes_database = {
    "paris": 450,
    "berlin": 1100,
    "madrid": 1700,
    "brussels": 320
}

def calculate_travel_time(distance_km, speed_kmh):
    time_h = distance_km / speed_kmh
    return time_h
   
def main():
    print("--- JSON Logistics Dispatch System ---")
    while True:
        print("\n---------------------------------")
        user_plate = input("Enter Truck ID (or type 'exit' to quit): ")
        
        if user_plate.lower() == "exit":
            print("Shutting down the Dispatch System. Goodbye!")
            break
            
        active_truck = Truck(plate_id=user_plate, max_capacity_kg=4000)
            
        print("Available destinations today: " + str(list(routes_database.keys())))
        destination = input("Enter destination city: ").lower()
        
        if destination in routes_database:
            distance = routes_database[destination]
            average_speed = 80
            estimated_time = calculate_travel_time(distance, average_speed)
            
            print(f"✅ ROUTE APPROVED for Truck {active_truck.plate_id}:")
            
            # 1. Create a Python dictionary representing our structured record
            dispatch_data = {
                "truck_id": active_truck.plate_id,
                "max_capacity_kg": active_truck.max_capacity_kg,
                "destination": destination.capitalize(),
                "distance_km": distance,
                "estimated_time_hours": estimated_time
            }
            
            # 2. Append this structured data into our file as a single line of JSON
            with open(LOG_FILE_NAME, "a") as log_file:
                # json.dumps() converts a Python dictionary into a clean JSON string line
                json_string = json.dumps(dispatch_data)
                log_file.write(json_string + "\n")
                
            print(f"💾 Dispatch successfully logged as JSON to {LOG_FILE_NAME}!")
            
        else:
            print(f"❌ ROUTE DENIED: No routing data available for '{destination}'.")

if __name__ == "__main__":
   main()