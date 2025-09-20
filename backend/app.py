# backend/app.py
from flask import Flask, jsonify, request
from flask_cors import CORS
import heapq
import math
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Sample Data
products = [
    {"id": 1, "name": "Laptop", "category": "Electronics", "weight": 2.5, "value": 800},
    {"id": 2, "name": "Smartphone", "category": "Electronics", "weight": 0.3, "value": 600},
    {"id": 3, "name": "Desk Chair", "category": "Furniture", "weight": 15.0, "value": 150},
]

suppliers = [
    {"id": 1, "name": "Tech Supplier Inc", "location": "New York", "rating": 4.5, 
     "delivery_time": 3, "products": [1, 2]},
    {"id": 2, "name": "Furniture World", "location": "Chicago", "rating": 4.2, 
     "delivery_time": 5, "products": [3]},
]

warehouses = [
    {"id": 1, "name": "East Coast Hub", "location": "New York", "capacity": 10000, 
     "inventory": {1: 150, 2: 300, 3: 50}},
    {"id": 2, "name": "Midwest Center", "location": "Chicago", "capacity": 8000, 
     "inventory": {1: 75, 2: 200, 3: 100}},
]

# Graph representation of logistics network
logistics_network = {
    "New York": {"Chicago": 800, "Boston": 200, "Philadelphia": 100},
    "Chicago": {"New York": 800, "Denver": 1000, "St. Louis": 300},
    "Boston": {"New York": 200},
    "Philadelphia": {"New York": 100},
    "Denver": {"Chicago": 1000, "Seattle": 1300},
    "St. Louis": {"Chicago": 300, "Dallas": 600},
    "Seattle": {"Denver": 1300},
    "Dallas": {"St. Louis": 600}
}

# Orders priority queue
orders = []
order_id_counter = 1

class Order:
    def __init__(self, id, product_id, quantity, destination, priority=0):
        self.id = id
        self.product_id = product_id
        self.quantity = quantity
        self.destination = destination
        self.priority = priority
        self.status = "Pending"
        self.created_at = datetime.now()
    
    def __lt__(self, other):
        return self.priority > other.priority

# Algorithm implementations
def dijkstra_shortest_path(graph, start, end):
    distances = {node: float('infinity') for node in graph}
    distances[start] = 0
    previous_nodes = {node: None for node in graph}
    pq = [(0, start)]
    
    while pq:
        current_distance, current_node = heapq.heappop(pq)
        
        if current_node == end:
            break
            
        if current_distance > distances[current_node]:
            continue
            
        for neighbor, weight in graph[current_node].items():
            distance = current_distance + weight
            
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                previous_nodes[neighbor] = current_node
                heapq.heappush(pq, (distance, neighbor))
    
    # Reconstruct path
    path = []
    current = end
    while current is not None:
        path.append(current)
        current = previous_nodes[current]
    
    path.reverse()
    return path, distances[end]

def calculate_eoq(demand, ordering_cost, holding_cost):
    return math.sqrt((2 * demand * ordering_cost) / holding_cost)

def forecast_demand(historical_data, periods=3):
    if len(historical_data) < periods:
        return sum(historical_data) / len(historical_data) if historical_data else 0
    return sum(historical_data[-periods:]) / periods

# API Routes
@app.route('/')
def home():
    return "Supply Chain Optimizer API"

@app.route('/api/products', methods=['GET'])
def get_products():
    return jsonify(products)

@app.route('/api/suppliers', methods=['GET'])
def get_suppliers():
    return jsonify(suppliers)

@app.route('/api/warehouses', methods=['GET'])
def get_warehouses():
    return jsonify(warehouses)

@app.route('/api/optimize-route', methods=['POST'])
def optimize_route():
    data = request.json
    start = data.get('start')
    end = data.get('end')
    
    if start not in logistics_network or end not in logistics_network:
        return jsonify({"error": "Invalid locations"}), 400
    
    path, distance = dijkstra_shortest_path(logistics_network, start, end)
    return jsonify({"path": path, "distance": distance})

@app.route('/api/calculate-inventory', methods=['POST'])
def calculate_inventory():
    data = request.json
    demand = data.get('demand', 0)
    ordering_cost = data.get('ordering_cost', 0)
    holding_cost = data.get('holding_cost', 0)
    
    if demand <= 0 or ordering_cost <= 0 or holding_cost <= 0:
        return jsonify({"error": "All values must be positive"}), 400
    
    eoq = calculate_eoq(demand, ordering_cost, holding_cost)
    return jsonify({"eoq": eoq})

@app.route('/api/forecast-demand', methods=['POST'])
def forecast_demand_endpoint():
    data = request.json
    historical_data = data.get('historical_data', [])
    
    if not all(isinstance(x, (int, float)) for x in historical_data):
        return jsonify({"error": "Historical data must be numeric"}), 400
    
    forecast = forecast_demand(historical_data)
    return jsonify({"forecast": forecast})

@app.route('/api/orders', methods=['GET'])
def get_orders():
    sorted_orders = sorted(orders, key=lambda x: x.priority, reverse=True)
    return jsonify([{
        "id": o.id,
        "product_id": o.product_id,
        "quantity": o.quantity,
        "destination": o.destination,
        "priority": o.priority,
        "status": o.status,
        "created_at": o.created_at.isoformat()
    } for o in sorted_orders])

@app.route('/api/orders', methods=['POST'])
def create_order():
    data = request.json
    product_id = data.get('product_id')
    quantity = data.get('quantity')
    destination = data.get('destination')
    priority = data.get('priority', 0)
    
    if not product_id or not quantity or not destination:
        return jsonify({"error": "Missing required fields"}), 400
    
    if not any(p['id'] == product_id for p in products):
        return jsonify({"error": "Product not found"}), 404
    
    global order_id_counter
    order = Order(order_id_counter, product_id, quantity, destination, priority)
    order_id_counter += 1
    heapq.heappush(orders, order)
    
    return jsonify({
        "id": order.id,
        "message": "Order created successfully"
    }), 201

@app.route('/api/process-order', methods=['POST'])
def process_order():
    if not orders:
        return jsonify({"message": "No orders to process"}), 404
    
    order = heapq.heappop(orders)
    order.status = "Processed"
    
    return jsonify({
        "id": order.id,
        "message": "Order processed successfully"
    })

if __name__ == '__main__':
    app.run(debug=True)