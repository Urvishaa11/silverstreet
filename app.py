from flask import Flask, request, jsonify
import json
import os
from datetime import datetime
from flask_cors import CORS  # Add this to allow frontend requests

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from your HTML pages

DATABASE_FILE = 'database.json'

# Load data
def load_data():
    if os.path.exists(DATABASE_FILE):
        with open(DATABASE_FILE, 'r') as f:
            return json.load(f)
    # Default empty structure
    return {
        "projects": [],
        "users": [],
        "inquiries": []
    }

# Save data
def save_data(data):
    with open(DATABASE_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# ─────────────────────────────────────────────
# PROJECTS
# ─────────────────────────────────────────────

@app.route('/api/projects', methods=['GET', 'POST'])
def handle_projects():
    data = load_data()
    
    if request.method == 'POST':
        new_project = request.json
        new_project['id'] = f"proj{int(datetime.now().timestamp() * 1000)}"
        new_project['createdAt'] = datetime.now().isoformat()
        new_project['likes'] = 0
        new_project['status'] = new_project.get('status', 'pending')  # default pending
        data['projects'].append(new_project)
        save_data(data)
        return jsonify(new_project), 201
    
    # GET - support ?status= filter
    status = request.args.get('status')
    if status:
        filtered = [p for p in data['projects'] if p['status'] == status]
        return jsonify(filtered)
    
    return jsonify(data['projects'])

@app.route('/api/projects/<project_id>', methods=['PUT'])
def update_project(project_id):
    data = load_data()
    for p in data['projects']:
        if p['id'] == project_id:
            updates = request.json
            p.update(updates)  # e.g. {"status": "approved"}
            save_data(data)
            return jsonify(p)
    return jsonify({"error": "Project not found"}), 404

# ─────────────────────────────────────────────
# USERS
# ─────────────────────────────────────────────

@app.route('/api/users', methods=['GET', 'POST'])
def handle_users():
    data = load_data()
    
    if request.method == 'POST':
        new_user = request.json
        if any(u['email'] == new_user['email'] for u in data['users']):
            return jsonify({"error": "Email already exists"}), 400
        
        new_user['id'] = f"user{int(datetime.now().timestamp() * 1000)}"
        new_user['createdAt'] = datetime.now().isoformat()
        data['users'].append(new_user)
        save_data(data)
        return jsonify(new_user), 201
    
    return jsonify(data['users'])

# (Optional) DELETE user - add if you need it
@app.route('/api/users/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    data = load_data()
    original_len = len(data['users'])
    data['users'] = [u for u in data['users'] if u['id'] != user_id]
    if len(data['users']) == original_len:
        return jsonify({"error": "User not found"}), 404
    save_data(data)
    return jsonify({"message": "User deleted"}), 200

# ─────────────────────────────────────────────
# INQUIRIES
# ─────────────────────────────────────────────

@app.route('/api/inquiries', methods=['GET', 'POST'])
def handle_inquiries():
    data = load_data()
    
    if request.method == 'POST':
        new_inquiry = request.json
        new_inquiry['id'] = f"inq{int(datetime.now().timestamp() * 1000)}"
        new_inquiry['createdAt'] = datetime.now().isoformat()
        new_inquiry['status'] = 'pending'
        data['inquiries'].append(new_inquiry)
        save_data(data)
        return jsonify(new_inquiry), 201
    
    return jsonify(data['inquiries'])

@app.route('/api/inquiries/<inquiry_id>', methods=['PUT'])
def update_inquiry(inquiry_id):
    data = load_data()
    for i in data['inquiries']:
        if i['id'] == inquiry_id:
            updates = request.json
            i.update(updates)  # e.g. {"status": "completed"}
            save_data(data)
            return jsonify(i)
    return jsonify({"error": "Inquiry not found"}), 404

# Run the server
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
