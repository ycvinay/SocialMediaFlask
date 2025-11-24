from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.config.extensions import db
from app.models import User, Post
from werkzeug.utils import secure_filename
import os

user_bp = Blueprint('user', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@user_bp.route('/me', methods=['GET'])
@jwt_required()
def get_my_profile():
    """Get current user's profile"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    return jsonify({'user': user.to_dict()}), 200

@user_bp.route('/profile/<int:user_id>', methods=['GET'])
@jwt_required()
def get_other_user_profile(user_id):
    """Get other user's profile"""
    current_user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    # TODO: Add friend status check
    return jsonify({'user': user.to_dict()}), 200

@user_bp.route('/update-profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile with optional avatar"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    try:
        data = request.form.get('data')
        if data:
            import json
            data = json.loads(data)
            if 'bio' in data:
                user.bio = data['bio']
            if 'name' in data:
                user.name = data['name']
        
        # Handle avatar upload
        if 'avatar' in request.files:
            file = request.files['avatar']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{user_id}_{file.filename}")
                file.save(os.path.join(current_app.config['AVATAR_FOLDER'], filename))
                user.avatar = filename
        
        db.session.commit()
        return jsonify({'message': 'Profile updated successfully', 'user': user.to_dict()}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500

@user_bp.route('/search', methods=['GET'])
def search_users():
    """Search users by username"""
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify({'users': []}), 200
    
    users = User.query.filter(User.username.ilike(f'%{query}%')).limit(20).all()
    return jsonify({'users': [u.to_dict() for u in users]}), 200

@user_bp.route('/explore', methods=['GET'])
@jwt_required()
def explore_users():
    """Explore/discover new users"""
    current_user_id = int(get_jwt_identity())
    
    # Get random users except current user
    users = User.query.filter(User.id != current_user_id).limit(10).all()
    
    return jsonify({'users': [u.to_dict() for u in users]}), 200
