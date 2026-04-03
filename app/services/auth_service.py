from app import db
from app.models.user import User
from flask_jwt_extended import create_access_token


def register_user(data):
    # Check if all required fields are present
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "viewer")  # default role is viewer

    if not name or not email or not password:
        return {"error": "Name, email and password are required"}, 400

    # Check if role is valid
    if role not in ["viewer", "analyst", "admin"]:
        return {"error": "Invalid role. Choose viewer, analyst or admin"}, 400

    # Check if email already exists
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return {"error": "Email already registered"}, 409

    # Create new user
    user = User(name=name, email=email, role=role)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return {"message": "User registered successfully", "user": user.to_dict()}, 201


def login_user(data):
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return {"error": "Email and password are required"}, 400

    # Find user by email
    user = User.query.filter_by(email=email).first()

    # Check if user exists and password is correct
    if not user or not user.check_password(password):
        return {"error": "Invalid email or password"}, 401

    # Check if user is active
    if not user.is_active:
        return {"error": "Account is inactive. Contact admin"}, 403

    # Generate JWT token
    access_token = create_access_token(identity=str(user.id))

    return {
        "message": "Login successful",
        "access_token": access_token,
        "user": user.to_dict()
    }, 200