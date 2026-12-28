"""Shared pytest fixtures using an isolated in-memory SQLite database."""

import os

# Set environment before importing the application/database modules.
os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["SECRET_KEY"] = "pytest-only-secret-key-do-not-use-in-production"

import pytest
from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine, get_db
from app.main import app


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def register_and_login(client: TestClient, username: str = "atik", email: str = "atik@example.com") -> str:
    response = client.post(
        "/auth/register",
        json={"username": username, "email": email, "password": "StrongPass123"},
    )
    assert response.status_code == 201
    login_response = client.post(
        "/auth/login", json={"username": username, "password": "StrongPass123"}
    )
    assert login_response.status_code == 200
    return login_response.json()["access_token"]


@pytest.fixture
def auth_headers(client):
    token = register_and_login(client)
    return {"Authorization": f"Bearer {token}"}
