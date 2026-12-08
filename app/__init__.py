import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

import click
from flask import Flask
from werkzeug.security import generate_password_hash

from .config import DevelopmentConfig, ProductionConfig, TestingConfig
from .extensions import db, migrate
from .models import User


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

    from .main import main as main_blueprint
    app.register_blueprint(main_blueprint)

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
