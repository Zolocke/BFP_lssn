import math
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from functools import wraps

import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db
from .models import Bill, User

main = Blueprint('main', __name__)


def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        unauthorized = (
            jsonify({
                "error": {
                    "code": "UNAUTHORIZED",
                    "message": "Invalid or missing token.",
                }
            }),
            401,
        )

        auth_header = request.headers.get("Authorization", "")
        parts = auth_header.split()
        if len(parts) != 2 or parts[0] != "Bearer":
            return unauthorized

        try:
            claims = jwt.decode(
                parts[1],
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"],
            )
            sub = claims.get("sub")
            if sub is None:
                return unauthorized
            g.user_id = int(sub)
        except jwt.ExpiredSignatureError:
            return (
                jsonify({
                    "error": {
                        "code": "UNAUTHORIZED",
                        "message": "Token has expired.",
                    }
                }),
                401,
            )
        except (jwt.PyJWTError, TypeError, ValueError):
            return unauthorized

        return fn(*args, **kwargs)

    return wrapper


@main.route('/')
def index():
    return jsonify(status='ok'), 200

@main.route('/health', methods=['GET'])
def health():
    return jsonify(status='ok'), 200


@main.route('/protected-test', methods=['GET'])
@require_auth
def protected_test():
    return jsonify({"message": "You reached the protected test route"}), 200


@main.route('/admin/ping', methods=['GET'])
@require_auth
def admin_ping():
    user = User.query.get(g.user_id)
    if user is None:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "User not found.",
            }
        }), 404

    if user.role != "admin":
        return jsonify({
            "error": {
                "code": "FORBIDDEN",
                "message": "Admin access required.",
            }
        }), 403

    return jsonify({"message": "pong"}), 200


@main.route('/users/me', methods=['GET'])
@require_auth
def get_me():
    user = User.query.get(g.user_id)
    if user is None:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "User not found.",
            }
        }), 404

    return jsonify({
        "id": user.id,
        "username": user.username,
        "created_at": user.created_at.isoformat(),
    }), 200


@main.route('/users/me', methods=['PATCH'])
@require_auth
def update_me():
    user = User.query.get(g.user_id)
    if user is None:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "User not found.",
            }
        }), 404

    data = request.get_json(silent=True)
    if data is None or not isinstance(data, dict):
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request body must be a JSON object.",
            }
        }), 400

    if "username" in data:
        username = data["username"]
        if not isinstance(username, str) or not username:
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Username is required.",
                }
            }), 400

        if len(username) < 3 or len(username) > 17:
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Username must be between 3 and 17 characters.",
                }
            }), 400

        existing = User.query.filter_by(username=username).first()
        if existing is not None and existing.id != user.id:
            return jsonify({
                "error": {
                    "code": "USERNAME_TAKEN",
                    "message": "That username is already in use.",
                }
            }), 409

        user.username = username

    db.session.commit()

    return jsonify({
        "id": user.id,
        "username": user.username,
        "created_at": user.created_at.isoformat(),
    }), 200


@main.route('/users/register', methods=['POST'])
def register():
    data = request.get_json(silent=True)

    if data is None or not isinstance(data, dict):
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request body must be JSON.",
            }
        }), 400

    username = data.get("username")

    if not isinstance(username, str) or not username:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Username is required.",
            }
        }), 400

    if len(username) < 3 or len(username) > 17:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Username must be between 3 and 17 characters.",
            }
        }), 400

    password = data.get("password")

    if not isinstance(password, str) or not password:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Password is required.",
            }
        }), 400

    if len(password) < 7 or len(password) > 100:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Password must be between 7 and 100 characters.",
            }
        }), 400

    display_name = data.get("display_name")
    if display_name is not None and display_name != "":
        if not isinstance(display_name, str):
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Display name must be a string.",
                }
            }), 400
        if len(display_name) > 17:
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Display name must be at most 17 characters.",
                }
            }), 400

    if User.query.filter_by(username=username).first() is not None:
        return jsonify({
            "error": {
                "code": "USERNAME_TAKEN",
                "message": "That username is already in use.",
            }
        }), 409

    user = User(
        username=username,
        password_hash=generate_password_hash(password),
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({
        "id": user.id,
        "username": user.username,
    }), 201


@main.route('/users/login', methods=['POST'])
def login():
    data = request.get_json(silent=True)

    if data is None or not isinstance(data, dict):
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request body must be JSON.",
            }
        }), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Username and password are required.",
            }
        }), 400

    unauthorized = (
        jsonify({
            "error": {
                "code": "UNAUTHORIZED",
                "message": "Invalid username or password.",
            }
        }),
        401,
    )

    user = User.query.filter_by(username=username).first()
    if user is None or not check_password_hash(user.password_hash, password):
        return unauthorized

    payload = {
        "sub": str(user.id),
        "role": "user",
        "exp": datetime.now(timezone.utc) + current_app.config["JWT_ACCESS_TOKEN_EXPIRES"],
    }
    access_token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm="HS256",
    )

    return jsonify({"access_token": access_token}), 200


@main.route('/bills', methods=['GET'])
@require_auth
def list_bills():
    raw_page = request.args.get("page")
    raw_per_page = request.args.get("per_page")

    try:
        page = 1 if raw_page is None else int(raw_page)
        per_page = 20 if raw_per_page is None else int(raw_per_page)
    except (TypeError, ValueError):
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "page and per_page must be integers.",
            }
        }), 400

    if page < 1 or per_page < 1 or per_page > 50:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "page must be >= 1 and per_page must be between 1 and 50.",
            }
        }), 400

    q = Bill.query.filter_by(user_id=g.user_id).order_by(Bill.id)
    total = q.count()
    pages = math.ceil(total / per_page)
    offset = (page - 1) * per_page
    items = q.offset(offset).limit(per_page).all()

    return jsonify({
        "items": [
            {
                "id": bill.id,
                "title": bill.title,
                "amount": str(bill.amount),
                "due_date": bill.due_date.isoformat(),
                "description": bill.description,
                "category": bill.category,
                "is_paid": bill.is_paid,
                "paid_at": bill.paid_at.isoformat() if bill.paid_at else None,
                "user_id": bill.user_id,
            }
            for bill in items
        ],
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }), 200


@main.route('/bills/<int:bill_id>', methods=['GET'])
@require_auth
def get_bill(bill_id):
    bill = Bill.query.filter_by(id=bill_id, user_id=g.user_id).first()
    if bill is None:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "Bill not found.",
            }
        }), 404

    return jsonify({
        "id": bill.id,
        "title": bill.title,
        "amount": str(bill.amount),
        "due_date": bill.due_date.isoformat(),
        "description": bill.description,
        "category": bill.category,
        "is_paid": bill.is_paid,
        "paid_at": bill.paid_at.isoformat() if bill.paid_at else None,
        "user_id": bill.user_id,
    }), 200


@main.route('/bills', methods=['POST'])
@require_auth
def create_bill():
    data = request.get_json(silent=True)

    if data is None or not isinstance(data, dict):
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request body must be JSON.",
            }
        }), 400

    title = data.get("title")
    if not isinstance(title, str) or not title:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Title is required.",
            }
        }), 400

    if len(title) > 50:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Title must be at most 50 characters.",
            }
        }), 400

    amount_raw = data.get("amount")
    if amount_raw is None:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Amount is required.",
            }
        }), 400

    try:
        amount = Decimal(str(amount_raw))
    except (InvalidOperation, TypeError, ValueError):
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Amount must be a number.",
            }
        }), 400

    due_date_raw = data.get("due_date")
    if not isinstance(due_date_raw, str) or not due_date_raw:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Due date is required.",
            }
        }), 400

    try:
        due_date = date.fromisoformat(due_date_raw)
    except ValueError:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Due date must be an ISO date (YYYY-MM-DD).",
            }
        }), 400

    description = data.get("description")
    if description is not None and not isinstance(description, str):
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Description must be a string.",
            }
        }), 400

    category = data.get("category")
    if category is not None:
        if not isinstance(category, str):
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Category must be a string.",
                }
            }), 400
        if len(category) > 20:
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Category must be at most 20 characters.",
                }
            }), 400

    bill = Bill(
        title=title,
        amount=amount,
        due_date=due_date,
        description=description,
        category=category,
        user_id=g.user_id,
    )
    db.session.add(bill)
    db.session.commit()

    return jsonify({
        "id": bill.id,
        "title": bill.title,
        "amount": str(bill.amount),
        "due_date": bill.due_date.isoformat(),
        "description": bill.description,
        "category": bill.category,
        "is_paid": bill.is_paid,
        "paid_at": bill.paid_at.isoformat() if bill.paid_at else None,
        "user_id": bill.user_id,
    }), 201


@main.route("/bills/<int:bill_id>", methods=["PATCH"])
@require_auth
def update_bill(bill_id):
    bill = Bill.query.get(bill_id)
    if bill is None:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "Bill not found.",
            }
        }), 404

    if bill.user_id != g.user_id:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "Bill not found.",
            }
        }), 404

    data = request.get_json(silent=True)
    if data is None or not isinstance(data, dict):
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request body must be a JSON object.",
            }
        }), 400

    if "title" in data:
        title = data["title"]
        if not isinstance(title, str) or not title:
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Title is required.",
                }
            }), 400
        if len(title) > 50:
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Title must be at most 50 characters.",
                }
            }), 400
        bill.title = title

    if "amount" in data:
        try:
            amount = Decimal(str(data["amount"]))
        except (InvalidOperation, TypeError, ValueError):
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Amount must be a number.",
                }
            }), 400
        bill.amount = amount

    if "due_date" in data:
        due_date_raw = data["due_date"]
        if not isinstance(due_date_raw, str) or not due_date_raw:
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Due date must be an ISO date (YYYY-MM-DD).",
                }
            }), 400
        try:
            bill.due_date = date.fromisoformat(due_date_raw)
        except ValueError:
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Due date must be an ISO date (YYYY-MM-DD).",
                }
            }), 400

    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Description must be a string.",
                }
            }), 400
        bill.description = description

    if "category" in data:
        category = data["category"]
        if category is not None:
            if not isinstance(category, str):
                return jsonify({
                    "error": {
                        "code": "VALIDATION_ERROR",
                        "message": "Category must be a string.",
                    }
                }), 400
            if len(category) > 20:
                return jsonify({
                    "error": {
                        "code": "VALIDATION_ERROR",
                        "message": "Category must be at most 20 characters.",
                    }
                }), 400
        bill.category = category

    if "is_paid" in data:
        is_paid = data["is_paid"]
        if not isinstance(is_paid, bool):
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "is_paid must be a boolean.",
                }
            }), 400
        bill.is_paid = is_paid

    if "paid_at" in data:
        paid_at_raw = data["paid_at"]
        if paid_at_raw is None:
            bill.paid_at = None
        elif isinstance(paid_at_raw, str) and paid_at_raw:
            try:
                bill.paid_at = datetime.fromisoformat(paid_at_raw.replace("Z", "+00:00"))
            except ValueError:
                return jsonify({
                    "error": {
                        "code": "VALIDATION_ERROR",
                        "message": "paid_at must be an ISO datetime or null.",
                    }
                }), 400
        else:
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "paid_at must be an ISO datetime or null.",
                }
            }), 400

    db.session.commit()

    return jsonify({
        "id": bill.id,
        "title": bill.title,
        "amount": str(bill.amount),
        "due_date": bill.due_date.isoformat(),
        "description": bill.description,
        "category": bill.category,
        "is_paid": bill.is_paid,
        "paid_at": bill.paid_at.isoformat() if bill.paid_at else None,
        "user_id": bill.user_id,
    }), 200


@main.route("/bills/<int:bill_id>", methods=["DELETE"])
@require_auth
def delete_bill(bill_id):
    bill = Bill.query.get(bill_id)
    if bill is None:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "Bill not found.",
            }
        }), 404

    if bill.user_id != g.user_id:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "Bill not found.",
            }
        }), 404

    db.session.delete(bill)
    db.session.commit()
    return ("", 204)
