from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.config.extensions import db
from app.models import FriendRequest, Friend, User

friend_bp = Blueprint('friend', __name__)

@friend_bp.route('/send-request/<int:receiver_id>', methods=['POST'])
@jwt_required()
def send_friend_request(receiver_id):
    """Send a friend request"""
    sender_id = int(get_jwt_identity())
    
    if sender_id == receiver_id:
        return jsonify({'message': 'You cannot send a request to yourself'}), 400
    
    try:
        # Check if already friends
        existing = Friend.query.filter(
            ((Friend.user1_id == sender_id) & (Friend.user2_id == receiver_id)) |
            ((Friend.user1_id == receiver_id) & (Friend.user2_id == sender_id))
        ).first()
        
        if existing:
            return jsonify({'message': 'You are already friends'}), 400
        
        # Check if request already exists
        req = FriendRequest.query.filter(
            ((FriendRequest.sender_id == sender_id) & (FriendRequest.receiver_id == receiver_id)) |
            ((FriendRequest.sender_id == receiver_id) & (FriendRequest.receiver_id == sender_id))
        ).first()
        
        if req:
            return jsonify({'message': 'Friend request already sent or received'}), 400
        
        # Create request
        friend_request = FriendRequest(sender_id=sender_id, receiver_id=receiver_id)
        db.session.add(friend_request)
        db.session.commit()
        
        return jsonify({'message': 'Friend request sent'}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500

@friend_bp.route('/respond-request', methods=['POST'])
@jwt_required()
def respond_to_request():
    """Accept or reject friend request"""
    receiver_id = int(get_jwt_identity())
    data = request.get_json()
    
    sender_id = data.get('senderId')
    action = data.get('action')
    
    if action not in ['accepted', 'rejected']:
        return jsonify({'message': 'Invalid action'}), 400
    
    try:
        req = FriendRequest.query.filter_by(sender_id=sender_id, receiver_id=receiver_id).first()
        
        if not req:
            return jsonify({'message': 'Friend request not found'}), 404
        
        if action == 'accepted':
            # Create friendship
            user1, user2 = min(sender_id, receiver_id), max(sender_id, receiver_id)
            friendship = Friend(user1_id=user1, user2_id=user2)
            db.session.add(friendship)
        
        # Delete request
        db.session.delete(req)
        db.session.commit()
        
        return jsonify({'message': f'Friend request {action}'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500

@friend_bp.route('/cancel-request/<int:receiver_id>', methods=['DELETE'])
@jwt_required()
def cancel_request(receiver_id):
    """Cancel pending friend request"""
    sender_id = int(get_jwt_identity())
    
    try:
        req = FriendRequest.query.filter_by(sender_id=sender_id, receiver_id=receiver_id, status='pending').first()
        
        if not req:
            return jsonify({'message': 'No pending request to cancel'}), 404
        
        db.session.delete(req)
        db.session.commit()
        
        return jsonify({'message': 'Friend request cancelled successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500

@friend_bp.route('/requests', methods=['GET'])
@jwt_required()
def get_friend_requests():
    """Get pending friend requests"""
    user_id = int(get_jwt_identity())
    
    try:
        requests = FriendRequest.query.filter_by(receiver_id=user_id, status='pending').all()
        return jsonify([r.to_dict() for r in requests]), 200
    
    except Exception as e:
        return jsonify({'message': 'Server error'}), 500

@friend_bp.route('/list', methods=['GET'])
@jwt_required()
def get_friends():
    """Get friends list"""
    user_id = int(get_jwt_identity())
    
    try:
        friends = db.session.query(Friend).filter(
            (Friend.user1_id == user_id) | (Friend.user2_id == user_id)
        ).all()
        
        friend_list = []
        for f in friends:
            friend_id = f.user2_id if f.user1_id == user_id else f.user1_id
            friend_user = User.query.get(friend_id)
            if friend_user:
                friend_list.append(friend_user.to_dict())
        
        return jsonify(friend_list), 200
    
    except Exception as e:
        return jsonify({'message': 'Server error'}), 500

@friend_bp.route('/remove/<int:friend_id>', methods=['DELETE'])
@jwt_required()
def remove_friend(friend_id):
    """Remove a friend"""
    user_id = int(get_jwt_identity())
    
    try:
        friendship = Friend.query.filter(
            ((Friend.user1_id == user_id) & (Friend.user2_id == friend_id)) |
            ((Friend.user1_id == friend_id) & (Friend.user2_id == user_id))
        ).first()
        
        if not friendship:
            return jsonify({'message': 'You both are not friends'}), 404
        
        db.session.delete(friendship)
        db.session.commit()
        
        return jsonify({'message': 'Friend removed successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500
