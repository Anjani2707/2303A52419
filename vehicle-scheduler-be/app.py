from flask import Flask, jsonify
from models import Depot, Vehicle, Task
import json

app = Flask(__name__)

# Sample data
DEPOTS = {
    1: Depot(id=1, name="Main Depot", location="City Center"),
    2: Depot(id=2, name="North Depot", location="North Zone"),
}

VEHICLES = {
    "26de68f-1c7a-4d57-9f3c-53f3d176d437": Vehicle(
        task_id="26de68f-1c7a-4d57-9f3c-53f3d176d437",
        duration=60,
        impact=5
    ),
    "73ca6d1d-516-4d7a-9f1e-670883fa6d37": Vehicle(
        task_id="73ca6d1d-516-4d7a-9f1e-670883fa6d37",
        duration=6,
        impact=2
    ),
    "4bdd22ee-bded-d5a8-a6cf-5294bdbd689f": Vehicle(
        task_id="4bdd22ee-bded-d5a8-a6cf-5294bdbd689f",
        duration=1,
        impact=3
    ),
}

@app.route('/api/depots', methods=['GET'])
def get_depots():
    """Get list of all depots"""
    depots = [
        {"ID": depot.id, "MechanicHours": 60}
        for depot in DEPOTS.values()
    ]
    return jsonify({"depots": depots}), 200

@app.route('/api/vehicles', methods=['GET'])
def get_vehicles():
    """Get list of all vehicles with their tasks"""
    vehicles = [
        {"TaskID": vehicle.task_id}
        for vehicle in VEHICLES.values()
    ]
    return jsonify({"vehicles": vehicles}), 200

@app.route('/api/tasks/optimize', methods=['POST'])
def optimize_tasks():
    """
    Optimize task selection using dynamic programming.
    Select tasks within budget to maximize impact score.
    """
    from scheduler import optimize_vehicle_maintenance
    
    budget_hours = 480  # 8 hours per vehicle * vehicles count
    tasks = list(VEHICLES.values())
    
    result = optimize_vehicle_maintenance(tasks, budget_hours)
    
    return jsonify({
        "selected_tasks": result["selected"],
        "total_impact": result["total_impact"],
        "total_duration": result["total_duration"],
        "efficiency": f"{result['efficiency']:.2f}"
    }), 200

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy"}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
