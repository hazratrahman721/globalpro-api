# Zaroori libraries ko import karna
import os
from flask import Flask, request, jsonify

# Flask App ko initialize karna
app = Flask(__name__)

# Data store karne ke liye global variables
gig_id_counter = 1
users = {}
gigs = []

# API Endpoint 1: User Registration
@app.route('/register', methods=['POST'])
def register_user():
    user_data = request.json
    username = user_data.get('username')
    if not username or not user_data.get('password'):
        return jsonify({"message": "Username and password are required!"}), 400
    if username in users:
        return jsonify({"message": "Username already exists!"}), 400
    users[username] = {
        "password": user_data.get('password'), "city": user_data.get('city'),
        "is_verified": False, "wallet_balance": 100.0
    }
    return jsonify({"message": f"User {username} registered successfully!"}), 201

# API Endpoint 2: Gig Post Karna
@app.route('/post_gig', methods=['POST'])
def post_gig():
    global gig_id_counter
    gig_data = request.json
    username = gig_data.get('username')
    if username not in users:
        return jsonify({"message": "User not found!"}), 404
    new_gig = {
        "gig_id": gig_id_counter, "posted_by": username, "title": gig_data.get('title'),
        "description": gig_data.get('description'), "post_type": gig_data.get('post_type'),
        "price": gig_data.get('price', 0.0), "status": "open",
        "assigned_to": None, "client": None
    }
    gigs.append(new_gig)
    gig_id_counter += 1
    return jsonify({"message": "Gig posted successfully!", "gig": new_gig}), 201

# API Endpoint 3: Gig Qubool Karna
@app.route('/accept_gig', methods=['POST'])
def accept_gig():
    data = request.json
    client_username = data.get('client_username')
    gig_id = data.get('gig_id')
    if not client_username or not gig_id:
        return jsonify({"message": "Client username and gig ID are required."}), 400
    if client_username not in users:
        return jsonify({"message": "Client user not found!"}), 404
    target_gig = next((g for g in gigs if g['gig_id'] == gig_id and g['status'] == 'open'), None)
    if not target_gig:
        return jsonify({"message": "Gig not found or is not open!"}), 404
    if client_username == target_gig['posted_by']:
        return jsonify({"message": "You cannot accept your own gig."}), 400
    if target_gig['post_type'] == 'paid':
        price = target_gig['price']
        if users[client_username]['wallet_balance'] < price:
            return jsonify({"message": "Not enough balance in your wallet!"}), 400
        users[client_username]['wallet_balance'] -= price
        target_gig['status'] = 'in_progress'
        target_gig['assigned_to'] = target_gig['posted_by']
        target_gig['client'] = client_username
        return jsonify({"message": f"Gig accepted! {price} has been held in escrow."})
    target_gig['status'] = 'in_progress'
    target_gig['client'] = client_username
    target_gig['assigned_to'] = target_gig['posted_by']
    return jsonify({"message": "Skill exchange started!"})

# API Endpoint 4: Gig Mukammal Karna
@app.route('/complete_gig', methods=['POST'])
def complete_gig():
    data = request.json
    gig_id = data.get('gig_id')
    completing_user = data.get('username')
    if not gig_id or not completing_user:
        return jsonify({"message": "Gig ID and username are required."}), 400
    target_gig = next((g for g in gigs if g['gig_id'] == gig_id), None)
    if not target_gig or target_gig['status'] != 'in_progress':
        return jsonify({"message": "Gig cannot be completed at this stage."}), 400
    if completing_user != target_gig['client']:
        return jsonify({"message": "Only the client can mark the gig as complete."}), 403
    if target_gig['post_type'] == 'paid':
        price = target_gig['price']
        hunarmand_username = target_gig['assigned_to']
        commission = price * 0.10
        amount_to_pay = price - commission
        users[hunarmand_username]['wallet_balance'] += amount_to_pay
        target_gig['status'] = 'completed'
        return jsonify({"message": f"Gig completed! {amount_to_pay} has been transferred."})
    target_gig['status'] = 'completed'
    return jsonify({"message": "Skill exchange completed successfully!"})

# Welcome message
@app.route('/')
def index():
    return "<h1>Freelancing App API is Running!</h1>"

# Code ko run karne ke liye zaroori block
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)