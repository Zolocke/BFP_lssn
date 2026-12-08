from datetime import datetime, timezone
from functools import wraps

import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db
from .models import User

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
    return 'ok'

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
    if user is None or user.role != "admin":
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

    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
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

    if data is None:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request body must be JSON.",
            }
        }), 400

    username = data.get("username")

    if not username:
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

    if not password:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Password is required.",
            }
        }), 400

    if len(password) < 7 or len(password) > 128:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Password must be between 7 and 128 characters.",
            }
        }), 400

    display_name = data.get("display_name")
    if display_name is not None and display_name != "":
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

    if data is None:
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
