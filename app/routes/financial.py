from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.services.financial_service import (
    create_record, get_all_records, get_record_by_id,
    update_record, delete_record, get_dashboard_summary,
    get_monthly_trends
)
from app.middleware.auth_middleware import role_required, jwt_required_custom

financial_bp = Blueprint("financial", __name__)


# ── Financial Records ──────────────────────────────────────────

@financial_bp.route("/records", methods=["GET"])
@jwt_required_custom()
def list_records():
    filters = {
        "type": request.args.get("type"),
        "category": request.args.get("category"),
        "from_date": request.args.get("from_date"),
        "to_date": request.args.get("to_date"),
        "page": request.args.get("page", 1),
        "per_page": request.args.get("per_page", 10)
    }
    response, status = get_all_records(filters)
    return jsonify(response), status


@financial_bp.route("/records/<int:record_id>", methods=["GET"])
@jwt_required_custom()
def get_record(record_id):
    response, status = get_record_by_id(record_id)
    return jsonify(response), status


@financial_bp.route("/records", methods=["POST"])
@role_required("admin")
def add_record():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    user_id = int(get_jwt_identity())
    response, status = create_record(data, user_id)
    return jsonify(response), status


@financial_bp.route("/records/<int:record_id>", methods=["PUT"])
@role_required("admin")
def edit_record(record_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    response, status = update_record(record_id, data)
    return jsonify(response), status


@financial_bp.route("/records/<int:record_id>", methods=["DELETE"])
@role_required("admin")
def remove_record(record_id):
    response, status = delete_record(record_id)
    return jsonify(response), status


# ── Dashboard ──────────────────────────────────────────────────

@financial_bp.route("/dashboard/summary", methods=["GET"])
@role_required("admin", "analyst")
def dashboard_summary():
    response, status = get_dashboard_summary()
    return jsonify(response), status


@financial_bp.route("/dashboard/trends", methods=["GET"])
@role_required("admin", "analyst")
def dashboard_trends():
    response, status = get_monthly_trends()
    return jsonify(response), status