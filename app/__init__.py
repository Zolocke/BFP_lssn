import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

import click
from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException
from werkzeug.security import generate_password_hash

from .config import DevelopmentConfig, ProductionConfig, TestingConfig
from .extensions import db, migrate
from .models import User

_STATUS_ERROR_CODES = {
    400: "VALIDATION_ERROR",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    500: "INTERNAL_SERVER_ERROR",
}

_DEFAULT_MESSAGES = {
    400: "Bad request.",
    401: "Unauthorized.",
    403: "Forbidden.",
    404: "Not found.",
    405: "Method not allowed.",
    500: "An unexpected error occurred.",
}


def create_app():
    config_name = os.getenv("FLASK_CONFIG", "development")
    config_map = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig,
    }
    instance_path = Path(__file__).resolve().parent / "instance"
    instance_path.mkdir(exist_ok=True)

    app = Flask(__name__, instance_path=str(instance_path))
    app.config.from_object(config_map[config_name])

    db.init_app(app)
    migrate.init_app(app, db)

    from .auth import auth as auth_blueprint
    from .main import main as main_blueprint
    app.register_blueprint(auth_blueprint)
    app.register_blueprint(main_blueprint)

    def _error_payload(code, message):
        return {"error": {"code": code, "message": message}}

    def _http_error_response(error):
        status = getattr(error, "code", None) or 500
        code = _STATUS_ERROR_CODES.get(status, "HTTP_ERROR")
        if status == 500:
            message = _DEFAULT_MESSAGES[500]
        elif status == 404:
            message = "Not found."
        else:
            message = getattr(error, "description", None) or _DEFAULT_MESSAGES.get(
                status, "Request failed."
            )
        return jsonify(_error_payload(code, message)), status

    @app.errorhandler(400)
    def handle_bad_request(error):
        return _http_error_response(error)

    @app.errorhandler(401)
    def handle_unauthorized(error):
        return _http_error_response(error)

    @app.errorhandler(403)
    def handle_forbidden(error):
        return _http_error_response(error)

    @app.errorhandler(404)
    def handle_not_found(error):
        return _http_error_response(error)

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return _http_error_response(error)

    @app.errorhandler(500)
    def handle_internal_server_error(error):
        return _http_error_response(error)

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        return _http_error_response(error)

    @app.cli.command("create-admin")
    @click.argument("username")
    @click.argument("password")
    def create_admin(username, password):
        """Create a user with role=admin."""
        if User.query.filter_by(username=username).first() is not None:
            raise click.ClickException(f"Username '{username}' is already taken.")

        user = User(
            username=username,
            password_hash=generate_password_hash(password),
            role="admin",
        )
        db.session.add(user)
        db.session.commit()
        click.echo(f"Created admin id={user.id} username={user.username} role={user.role}")

    return app
