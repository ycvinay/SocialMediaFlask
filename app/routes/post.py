from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.config.extensions import db
from app.models import Post, Like, Comment, User, Friend
from werkzeug.utils import secure_filename
import os

post_bp = Blueprint('post', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_post_with_user(post):
    """Convert post to dict with user info"""
    post_dict = post.to_dict()
    return post_dict

@post_bp.route('/create', methods=['POST'])
@jwt_required()
def create_post():
    """Create a new post"""
    user_id = int(get_jwt_identity())
    data = request.form.get('data')
    
    try:
        import json
        if data:
            data = json.loads(data)
        else:
            data = {}
        
        content = data.get('content', '')
        if not content:
            return jsonify({'message': 'Content is required'}), 400
        
        # Handle image upload
        image = None
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{user_id}_{file.filename}")
                file.save(os.path.join(current_app.config['POST_FOLDER'], filename))
                image = filename
        
        post = Post(user_id=user_id, content=content, image=image)
        db.session.add(post)
        db.session.commit()
        
        return jsonify({'message': 'Post created successfully', 'post': get_post_with_user(post)}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/<int:post_id>', methods=['GET'])
@jwt_required()
def get_post(post_id):
    """Get a specific post by ID"""
    try:
        post = Post.query.get(post_id)
        if not post:
            return jsonify({'message': 'Post not found'}), 404
        return jsonify(get_post_with_user(post)), 200
    except Exception as e:
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/edit/<int:post_id>', methods=['PUT'])
@jwt_required()
def edit_post(post_id):
    """Edit a post"""
    user_id = int(get_jwt_identity())
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'message': 'Post not found'}), 404
    
    if post.user_id != user_id:
        return jsonify({'message': 'Unauthorized'}), 403
    
    try:
        data = request.form.get('data')
        if data:
            import json
            data = json.loads(data)
            if 'content' in data:
                post.content = data['content']
        
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{user_id}_{file.filename}")
                file.save(os.path.join(current_app.config['POST_FOLDER'], filename))
                post.image = filename
        
        db.session.commit()
        return jsonify({'message': 'Post updated successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/delete/<int:post_id>', methods=['DELETE'])
@jwt_required()
def delete_post(post_id):
    """Delete a post"""
    user_id = int(get_jwt_identity())
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'message': 'Post not found'}), 404
    
    if post.user_id != user_id:
        return jsonify({'message': 'Unauthorized'}), 403
    
    try:
        db.session.delete(post)
        db.session.commit()
        return jsonify({'message': 'Post deleted successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/feed', methods=['GET'])
@jwt_required()
def get_feed():
    """Get feed posts (user's posts + friends' posts)"""
    user_id = int(get_jwt_identity())
    
    try:
        # Get friends
        friends = db.session.query(Friend.user1_id, Friend.user2_id).filter(
            (Friend.user1_id == user_id) | (Friend.user2_id == user_id)
        ).all()
        
        friend_ids = set()
        for f in friends:
            if f.user1_id == user_id:
                friend_ids.add(f.user2_id)
            else:
                friend_ids.add(f.user1_id)
        
        # Get posts from user and friends
        posts = Post.query.filter(
            (Post.user_id == user_id) | (Post.user_id.in_(friend_ids))
        ).order_by(Post.created_at.desc()).limit(10).all()
        
        return jsonify([get_post_with_user(p) for p in posts]), 200
    
    except Exception as e:
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/myPosts', methods=['GET'])
@jwt_required()
def get_my_posts():
    """Get current user's posts"""
    user_id = int(get_jwt_identity())
    
    try:
        posts = Post.query.filter_by(user_id=user_id).order_by(Post.created_at.desc()).all()
        return jsonify([get_post_with_user(p) for p in posts]), 200
    
    except Exception as e:
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/user/posts/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user_posts(user_id):
    """Get specific user's posts"""
    try:
        posts = Post.query.filter_by(user_id=user_id).order_by(Post.created_at.desc()).all()
        return jsonify([get_post_with_user(p) for p in posts]), 200
    
    except Exception as e:
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/like', methods=['POST'])
@jwt_required()
def like_post():
    """Like a post"""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    post_id = data.get('postId')
    
    try:
        # Check if already liked
        existing = Like.query.filter_by(user_id=user_id, post_id=post_id).first()
        if existing:
            return jsonify({'message': 'You already liked this post'}), 400
        
        like = Like(user_id=user_id, post_id=post_id)
        db.session.add(like)
        db.session.commit()
        
        return jsonify({'message': 'Post liked successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/unlike', methods=['POST'])
@jwt_required()
def unlike_post():
    """Unlike a post"""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    post_id = data.get('postId')
    
    try:
        like = Like.query.filter_by(user_id=user_id, post_id=post_id).first()
        if not like:
            return jsonify({'message': 'You have not liked this post'}), 400
        
        db.session.delete(like)
        db.session.commit()
        
        return jsonify({'message': 'Post unliked'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/<int:post_id>/liked-users', methods=['GET'])
def get_users_who_liked(post_id):
    """Get users who liked a post"""
    try:
        likes = Like.query.filter_by(post_id=post_id).all()
        users = [User.query.get(l.user_id).to_dict() for l in likes]
        return jsonify({'users': users}), 200
    
    except Exception as e:
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/comments/add', methods=['POST'])
@jwt_required()
def add_comment():
    """Add comment to post"""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    post_id = data.get('postId')
    content = data.get('content')
    
    if not content:
        return jsonify({'message': 'Content is required'}), 400
    
    try:
        comment = Comment(post_id=post_id, user_id=user_id, content=content)
        db.session.add(comment)
        db.session.commit()
        
        return jsonify({'message': 'Comment added successfully'}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/comments/<int:post_id>', methods=['GET'])
@jwt_required()
def get_comments(post_id):
    """Get comments for a post"""
    try:
        comments = Comment.query.filter_by(post_id=post_id).order_by(Comment.created_at.desc()).all()
        return jsonify([c.to_dict() for c in comments]), 200
    
    except Exception as e:
        return jsonify({'message': 'Server error'}), 500

@post_bp.route('/likes/<int:post_id>', methods=['GET'])
@jwt_required()
def get_likes(post_id):
    """Get likes for a post"""
    try:
        likes = Like.query.filter_by(post_id=post_id).order_by(Like.created_at.desc()).all()
        users = [User.query.get(l.user_id).to_dict() for l in likes]
        return jsonify({'likes': users}), 200
    
    except Exception as e:
        return jsonify({'message': 'Server error'}), 500
