import pytest
from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.seed import load_demo_data

@pytest.fixture()
def app():
    app=create_app(TestConfig)
    with app.app_context(): db.create_all(); load_demo_data()
    yield app
    with app.app_context(): db.session.remove(); db.drop_all()

@pytest.fixture()
def client(app): return app.test_client()
