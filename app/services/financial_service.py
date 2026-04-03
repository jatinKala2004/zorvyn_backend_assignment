from app import db
from app.models.financial import FinancialRecord
from datetime import datetime, date
from sqlalchemy import func


def create_record(data, user_id):
    amount = data.get("amount")
    type_ = data.get("type")
    category = data.get("category")
    record_date = data.get("date")
    notes = data.get("notes", "")

    # Validate required fields
    if not amount or not type_ or not category or not record_date:
        return {"error": "Amount, type, category and date are required"}, 400

    # Validate amount
    if not isinstance(amount, (int, float)) or amount <= 0:
        return {"error": "Amount must be a positive number"}, 400

    # Validate type
    if type_ not in ["income", "expense"]:
        return {"error": "Type must be income or expense"}, 400

    # Validate and parse date
    try:
        parsed_date = datetime.strptime(record_date, "%Y-%m-%d").date()
    except ValueError:
        return {"error": "Date must be in YYYY-MM-DD format"}, 400

    record = FinancialRecord(
        amount=amount,
        type=type_,
        category=category,
        date=parsed_date,
        notes=notes,
        created_by=user_id
    )

    db.session.add(record)
    db.session.commit()

    return {"message": "Record created successfully", "record": record.to_dict()}, 201


def get_all_records(filters):
    query = FinancialRecord.query.filter_by(is_deleted=False)

    # Filter by type
    if filters.get("type"):
        query = query.filter_by(type=filters["type"])

    # Filter by category
    if filters.get("category"):
        query = query.filter_by(category=filters["category"])

    # Filter by date range
    if filters.get("from_date"):
        try:
            from_date = datetime.strptime(filters["from_date"], "%Y-%m-%d").date()
            query = query.filter(FinancialRecord.date >= from_date)
        except ValueError:
            return {"error": "from_date must be in YYYY-MM-DD format"}, 400

    if filters.get("to_date"):
        try:
            to_date = datetime.strptime(filters["to_date"], "%Y-%m-%d").date()
            query = query.filter(FinancialRecord.date <= to_date)
        except ValueError:
            return {"error": "to_date must be in YYYY-MM-DD format"}, 400

    page = int(filters.get("page", 1))
    per_page = int(filters.get("per_page", 10))

    paginated = query.order_by(FinancialRecord.date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return {
        "records": [r.to_dict() for r in paginated.items],
        "total": paginated.total,
        "page": paginated.page,
        "per_page": paginated.per_page,
        "total_pages": paginated.pages
    }, 200


def get_record_by_id(record_id):
    record = FinancialRecord.query.get(record_id)
    if not record or record.is_deleted:
        return {"error": "Record not found"}, 404
    return {"record": record.to_dict()}, 200


def update_record(record_id, data):
    record = FinancialRecord.query.get(record_id)
    if not record:
        return {"error": "Record not found"}, 404

    if "amount" in data:
        if not isinstance(data["amount"], (int, float)) or data["amount"] <= 0:
            return {"error": "Amount must be a positive number"}, 400
        record.amount = data["amount"]

    if "type" in data:
        if data["type"] not in ["income", "expense"]:
            return {"error": "Type must be income or expense"}, 400
        record.type = data["type"]

    if "category" in data:
        record.category = data["category"]

    if "date" in data:
        try:
            record.date = datetime.strptime(data["date"], "%Y-%m-%d").date()
        except ValueError:
            return {"error": "Date must be in YYYY-MM-DD format"}, 400

    if "notes" in data:
        record.notes = data["notes"]

    db.session.commit()
    return {"message": "Record updated successfully", "record": record.to_dict()}, 200


def delete_record(record_id):
    record = FinancialRecord.query.get(record_id)
    if not record or record.is_deleted:
        return {"error": "Record not found"}, 404

    # Soft delete — mark as deleted instead of removing from database
    record.is_deleted = True
    db.session.commit()
    return {"message": "Record deleted successfully"}, 200


def get_dashboard_summary():
    # Total income
    total_income = db.session.query(
        func.sum(FinancialRecord.amount)
    ).filter_by(type="income").scalar() or 0

    # Total expenses
    total_expense = db.session.query(
        func.sum(FinancialRecord.amount)
    ).filter_by(type="expense").scalar() or 0

    # Net balance
    net_balance = total_income - total_expense

    # Category wise totals
    category_totals = db.session.query(
        FinancialRecord.category,
        FinancialRecord.type,
        func.sum(FinancialRecord.amount).label("total")
    ).group_by(FinancialRecord.category, FinancialRecord.type).all()

    categories = [
        {"category": row.category, "type": row.type, "total": row.total}
        for row in category_totals
    ]

    # Recent 5 records
    recent = FinancialRecord.query.order_by(
        FinancialRecord.created_at.desc()
    ).limit(5).all()

    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "net_balance": net_balance,
        "category_totals": categories,
        "recent_activity": [r.to_dict() for r in recent]
    }, 200


def get_monthly_trends():
    results = db.session.query(
        func.to_char(FinancialRecord.date, "YYYY-MM").label("month"),
        FinancialRecord.type,
        func.sum(FinancialRecord.amount).label("total")
    ).group_by("month", FinancialRecord.type).order_by("month").all()

    trends = [
        {"month": row.month, "type": row.type, "total": row.total}
        for row in results
    ]

    return {"monthly_trends": trends}, 200