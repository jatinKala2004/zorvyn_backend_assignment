from app import db
from app.models.user import User


def get_all_users():
    users = User.query.all()
    return {"users": [user.to_dict() for user in users]}, 200


def get_user_by_id(user_id):
    user = User.query.get(user_id)
    if not user:
        return {"error": "User not found"}, 404
    return {"user": user.to_dict()}, 200


def update_user(user_id, data):
    user = User.query.get(user_id)
    if not user:
        return {"error": "User not found"}, 404

    # Update name if provided
    if "name" in data:
        if not data["name"].strip():
            return {"error": "Name cannot be empty"}, 400
        user.name = data["name"]

    # Update role if provided
    if "role" in data:
        if data["role"] not in ["viewer", "analyst", "admin"]:
            return {"error": "Invalid role. Choose viewer, analyst or admin"}, 400
        user.role = data["role"]

    # Update status if provided
    if "is_active" in data:
        if not isinstance(data["is_active"], bool):
            return {"error": "is_active must be true or false"}, 400
        user.is_active = data["is_active"]

    db.session.commit()
    return {"message": "User updated successfully", "user": user.to_dict()}, 200


def delete_user(user_id, current_user_id):
    user = User.query.get(user_id)
    if not user:
        return {"error": "User not found"}, 404

    # Prevent admin from deleting themselves
    if user.id == current_user_id:
        return {"error": "You cannot delete your own account"}, 400

    db.session.delete(user)
    db.session.commit()
    return {"message": "User deleted successfully"}, 200