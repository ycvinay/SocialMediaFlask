from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from app.config.extensions import db
from app.models import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.get_json()
    
    # Validate required fields
    if not all(k in data for k in ['username', 'name', 'email', 'password']):
        return jsonify({'message': 'All fields are required'}), 400
    
    # Validate password length
    if len(data['password']) < 6:
        return jsonify({'message': 'Password should contain more than 6 characters'}), 400
    
    # Check for duplicate email
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already registered'}), 409
    
    # Check for duplicate username
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already registered'}), 409
    
    try:
        # Create new user
        user = User(
            username=data['username'],
            name=data['name'],
            email=data['email']
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({'message': 'User registered successfully'}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user and return JWT token"""
    data = request.get_json()
    
    # Validate required fields
    if not data.get('username') or not data.get('password'):
        return jsonify({'message': 'Username and password required'}), 400
    
    try:
        # Find user by username
        user = User.query.filter_by(username=data['username']).first()
        
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        # Verify password
        if not user.check_password(data['password']):
            return jsonify({'message': 'Invalid credentials'}), 401
        
        # Create JWT token (convert user.id to string)
        access_token = create_access_token(identity=str(user.id))
        
        return jsonify({
            'message': 'Login successful',
            'token': access_token,
            'user': {
                'id': user.id,
                'username': user.username,
                'name': user.name,
                'email': user.email,
                'avatar': user.avatar,
                'bio': user.bio
            }
        }), 200
    
    except Exception as e:
        return jsonify({'message': 'Server error'}), 500
