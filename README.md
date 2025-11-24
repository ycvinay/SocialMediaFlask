# SocialMediaJS - Flask Backend API

A Flask-based backend API for a social media application with all features from the Node.js version.

## Overview

This is a complete Flask rewrite of the SocialMediaJS backend, featuring:
- User authentication with JWT
- User profiles and management
- Post creation and management (likes, comments)
- Friend system with requests
- File uploads (avatars and post images)
- SQLAlchemy ORM for database operations

## Tech Stack

- **Framework**: Flask 2.3.3
- **Database**: MySQL with SQLAlchemy ORM
- **Authentication**: JWT (Flask-JWT-Extended)
- **Database Driver**: PyMySQL
- **CORS**: Flask-CORS
- **Environment**: python-dotenv

## Project Structure

```
flask_backend/
├── app/
│   ├── config/
│   │   ├── config.py          # Configuration classes
│   │   └── extensions.py      # Flask extensions initialization
│   ├── models/
│   │   └── __init__.py        # Database models (User, Post, Like, Comment, etc)
│   ├── routes/
│   │   ├── auth.py            # Authentication endpoints
│   │   ├── user.py            # User endpoints
│   │   ├── post.py            # Post endpoints
│   │   ├── friend.py          # Friend endpoints
│   │   └── __init__.py        # Blueprint registration
│   ├── middleware/
│   ├── utils/
│   └── __init__.py            # App factory
├── uploads/
│   ├── avatars/               # User avatars
│   └── posts/                 # Post images
├── run.py                      # Entry point
├── requirements.txt            # Dependencies
├── .env.example               # Environment template
└── .gitignore                 # Git ignore rules
```

## Installation

### 1. Clone and Setup

```bash
cd flask_backend
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your database credentials
```

### 4. Create Database

```bash
# Use the database setup script
mysql -u root -p < ../backend/DATABASE_SETUP.sql
```

### 5. Run Server

```bash
python run.py
```

Server will start on `http://localhost:5000`

## API Endpoints

### Authentication (2 endpoints)
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user

### User Profile (5 endpoints)
- `GET /api/user/me` - Get current user
- `GET /api/user/profile/<id>` - Get user profile
- `PUT /api/user/update-profile` - Update profile
- `GET /api/user/search` - Search users
- `GET /api/user/explore` - Discover users

### Posts (11 endpoints)
- `POST /api/posts/create` - Create post
- `PUT /api/posts/edit/<id>` - Edit post
- `DELETE /api/posts/delete/<id>` - Delete post
- `GET /api/posts/feed` - Get feed
- `GET /api/posts/myPosts` - Get my posts
- `GET /api/posts/user/posts/<id>` - Get user posts
- `POST /api/posts/like` - Like post
- `POST /api/posts/unlike` - Unlike post
- `POST /api/posts/comments/add` - Add comment
- `GET /api/posts/comments/<id>` - Get comments
- `GET /api/posts/likes/<id>` - Get likes

### Friends (6 endpoints)
- `POST /api/friends/send-request/<id>` - Send friend request
- `POST /api/friends/respond-request` - Accept/reject request
- `DELETE /api/friends/cancel-request/<id>` - Cancel request
- `GET /api/friends/requests` - Get friend requests
- `GET /api/friends/list` - Get friends list
- `DELETE /api/friends/remove/<id>` - Remove friend

## Models

### User
- id, username, name, email, password, avatar, bio, timestamps

### Post
- id, user_id, content, image, timestamps

### Like
- id, user_id, post_id, timestamps (unique constraint on user_id + post_id)

### Comment
- id, post_id, user_id, content, timestamps

### Friend
- id, user1_id, user2_id, timestamps

### FriendRequest
- id, sender_id, receiver_id, status, timestamps

## Comparison with Node.js Version

| Feature | Node.js | Flask |
|---------|---------|-------|
| Language | JavaScript | Python |
| Framework | Express.js | Flask |
| ORM | Raw SQL | SQLAlchemy |
| Auth | JWT (manual) | JWT-Extended |
| Database | MySQL2 | SQLAlchemy + PyMySQL |
| CORS | cors package | Flask-CORS |
| File Upload | Multer | werkzeug |

## Database Schema

The Flask version uses the same database schema as the Node.js version. You can use the same `DATABASE_SETUP.sql` file.

### Tables
- users
- posts
- likes
- comments
- friends
- friend_requests
- notifications

## Development

### Running Tests

```bash
python -m pytest tests/
```

### Creating New Route

1. Create function in appropriate route file (user.py, post.py, etc)
2. Decorate with `@route_bp.route()` and `@jwt_required()` if needed
3. Import in `routes/__init__.py`

### Adding New Model

1. Create class in `app/models/__init__.py` inheriting from `db.Model`
2. Define columns and relationships
3. Update database: `db.create_all()`

## Security Features

✅ JWT token-based authentication (24-hour expiration)  
✅ Password hashing with werkzeug  
✅ CORS protection  
✅ Protected routes via decorators  
✅ SQL injection prevention via SQLAlchemy  
✅ Environment variable configuration  

## Environment Variables

```env
PORT=5000
FLASK_ENV=development
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=password
DB_NAME=socialmedia
JWT_SECRET=your-secret-key-change-this
```

## Troubleshooting

**Import Errors**: Make sure virtual environment is activated  
**Database Errors**: Verify MySQL credentials and DATABASE_SETUP.sql ran successfully  
**Port Already in Use**: Change PORT in .env file  
**File Upload Errors**: Check /uploads directory permissions  

## Next Steps

- [ ] Add input validation (WTForms or Marshmallow)
- [ ] Add comprehensive error handling
- [ ] Create automated tests (pytest)
- [ ] Add API documentation (Flask-RESTSwagger)
- [ ] Implement rate limiting (Flask-Limiter)
- [ ] Add caching (Flask-Caching)
- [ ] Create admin panel
- [ ] Deploy to production

## License

ISC
