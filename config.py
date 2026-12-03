"""Configurations de l'application."""
import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Configuration commune."""
    SECRET_KEY = "9c1f6a2e-4b7d-4e0a-9f3b-6d2c8e5a7b14"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    BOOTSTRAP_SERVE_LOCAL = True


class ProductionConfig(Config):
    """Configuration de production."""
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, 'monApp.db')


class TestingConfig(Config):
    """Configuration de test."""
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
