from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.services.user_service import get_all_users, get_user_by_id, update_user, delete_user
from app.middleware.auth_middleware import role_required

users_bp = Blueprint("users", __name__)


@users_bp.route("/", methods=["GET"])
@role_required("admin")
def list_users():
    response, status = get_all_users()
    return jsonify(response), status


@users_bp.route("/<int:user_id>", methods=["GET"])
@role_required("admin")
def get_user(user_id):
    response, status = get_user_by_id(user_id)
    return jsonify(response), status


@users_bp.route("/<int:user_id>", methods=["PATCH"])
@role_required("admin")
def update_user_route(user_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    response, status = update_user(user_id, data)
    return jsonify(response), status


@users_bp.route("/<int:user_id>", methods=["DELETE"])
@role_required("admin")
def delete_user_route(user_id):
    current_user_id = int(get_jwt_identity())
    response, status = delete_user(user_id, current_user_id)
    return jsonify(response), status