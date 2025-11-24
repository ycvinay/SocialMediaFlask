from flask import Blueprint

auth_bp = Blueprint('auth', __name__)
user_bp = Blueprint('user', __name__)
post_bp = Blueprint('post', __name__)
friend_bp = Blueprint('friend', __name__)

# Import routes to register blueprints
from app.routes.auth import auth_bp
from app.routes.user import user_bp
from app.routes.post import post_bp
from app.routes.friend import friend_bp

__all__ = ['auth_bp', 'user_bp', 'post_bp', 'friend_bp']
