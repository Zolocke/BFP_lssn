from datetime import timedelta
import os


def database_uri(default=None):
    url = os.getenv("DATABASE_URL", default)
    if not url:
        return url
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg2://" + url[len("postgresql://"):]
    return url


class Config:
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv("JWT_SECRET")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=30)
    SQLALCHEMY_DATABASE_URI = database_uri()


class DevelopmentConfig(Config):
    SQLALCHEMY_DATABASE_URI = database_uri("sqlite:///dev.db")


class TestingConfig(Config):
    SQLALCHEMY_DATABASE_URI = database_uri("sqlite:///test.db")


class ProductionConfig(Config):
    SQLALCHEMY_DATABASE_URI = database_uri()
