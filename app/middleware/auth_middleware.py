from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.models.user import User

def role_required(*allowed_roles):
    """
    Decorator that checks if the logged in user has the required role.
    Usage: @role_required("admin") or @role_required("admin", "analyst")
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            # Step 1: Verify JWT token is present and valid
            verify_jwt_in_request()

            # Step 2: Get current user id from token
            user_id = get_jwt_identity()

            # Step 3: Fetch user from database
            user = User.query.get(user_id)

            # Step 4: Check if user exists and is active
            if not user or not user.is_active:
                return jsonify({"error": "User not found or inactive"}), 403

            # Step 5: Check if user's role is allowed
            if user.role not in allowed_roles:
                return jsonify({"error": f"Access denied. Required roles: {list(allowed_roles)}"}), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator


def jwt_required_custom():
    """
    Decorator that only checks if user is logged in (any role allowed).
    Usage: @jwt_required_custom()
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.get(user_id)

            if not user or not user.is_active:
                return jsonify({"error": "User not found or inactive"}), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator