# les fixtures pytest sont reçues en paramètre sous leur propre nom
# pylint: disable=redefined-outer-name
"""Fixtures communes aux tests."""
import pytest
from monApp import create_app
from monApp.app import db


@pytest.fixture
def testapp():
    """Fournit une application de test avec une base vide."""
    app = create_app("config.TestingConfig")
    with app.app_context():
        db.create_all()
    yield app


@pytest.fixture
def client(testapp):
    """Fournit un client HTTP de test."""
    return testapp.test_client()


@pytest.fixture
def runner(testapp):
    """Fournit un lanceur de commandes de test."""
    return testapp.test_cli_runner()
