from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import os
import hashlib
import requests

app = Flask(__name__)
CORS(app)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'your-secret-key-change-in-production'
db = SQLAlchemy(app)
jwt = JWTManager(app)

# Import actual functions
from models.disease_model import predict_disease
from utils.irrigation import calculate_water

# Database Model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

# Create tables
with app.app_context():
    db.create_all()

# Routes
@app.route('/')
def home():
    return jsonify({'message': 'Smart Irrigation Backend is running!', 'status': 'success'})

@app.route('/signup', methods=['POST'])
def signup():
    try:
        data = request.json
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
        
        hashed_pw = hashlib.sha256(password.encode()).hexdigest()
        
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'User already exists'}), 400
        
        new_user = User(email=email, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({'message': 'User created successfully'}), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/signin', methods=['POST'])
def signin():
    try:
        data = request.json
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
        
        hashed_pw = hashlib.sha256(password.encode()).hexdigest()
        user = User.query.filter_by(email=email).first()
        
        if user and user.password == hashed_pw:
            access_token = create_access_token(identity=user.id)
            return jsonify({
                'message': 'Login successful',
                'token': access_token,
                'user_id': user.id
            })
        
        return jsonify({'error': 'Invalid credentials'}), 401
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/dashboard', methods=['GET'])
def dashboard():  # Removed @jwt_required()
    return jsonify({
        'message': 'Dashboard data loaded successfully',
        'status': 'success',
        'data': {
            'farm_stats': {
                'total_crops': 25,
                'healthy_plants': 18,
                'needs_attention': 3,
                'irrigation_schedule': 'Daily 6:00 AM'
            },
            'market_overview': {
                'wheat': {'price': 45, 'trend': 'up'},
                'rice': {'price': 55, 'trend': 'stable'},
                'tomato': {'price': 60, 'trend': 'up'}
            },
            'quick_actions': [
                'Check irrigation schedule',
                'View crop health',
                'Compare market prices'
            ]
        }
    })

@app.route('/crop-disease', methods=['POST'])
def crop_disease_api():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        image_file = request.files['image']
        if image_file.filename == '':
            return jsonify({'error': 'No image selected'}), 400
        
        # Use the actual model prediction
        result = predict_disease(image_file.read())
        return jsonify({'result': result, 'status': 'success'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/smart-irrigation', methods=['POST'])
def smart_irrigation_api():
    try:
        data = request.json
        soil_type = data.get('soilType')
        weather = data.get('weather')
        crop_type = data.get('cropType')
        area = data.get('area', 1)
        crop_stage = data.get('cropStage', 'mid-season')
        
        if not all([soil_type, weather, crop_type]):
            return jsonify({'error': 'Missing required parameters'}), 400
        
        # Use the actual calculation function
        result = calculate_water(soil_type, weather, crop_type, area, crop_stage)
        return jsonify({'result': result, 'status': 'success'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/market-price', methods=['POST'])
def market_price_api():
    try:
        data = request.json
        crop_type = data.get('cropName')
        quantity = data.get('quantity', 1)
        location = data.get('location', 'unknown')
        
        # Mock market data (replace with real API call)
        markets = [
            {"name": "Local Market", "price": 45, "distance": "0-5 km", "rating": 4.2},
            {"name": "Nearest City Market", "price": 55, "distance": "20-30 km", "rating": 4.5},
            {"name": "Regional Wholesale Market", "price": 62, "distance": "50-100 km", "rating": 4.7},
            {"name": "State Capital Market", "price": 58, "distance": "100-200 km", "rating": 4.6}
        ]
        
        best_market = max(markets, key=lambda x: x['price'])
        local_price = markets[0]['price']
        extra_profit = (best_market['price'] - local_price) * float(quantity)
        
        return jsonify({
            'markets': markets,
            'best_market': best_market,
            'crop_type': crop_type,
            'quantity': quantity,
            'extra_profit': extra_profit,
            'status': 'success'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/routes')
def list_routes():
    routes = []
    for rule in app.url_map.iter_rules():
        routes.append({
            'endpoint': rule.endpoint,
            'methods': list(rule.methods),
            'path': str(rule)
        })
    return jsonify(routes)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)