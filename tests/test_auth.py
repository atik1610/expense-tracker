"""Authentication tests."""


def test_register_and_login_returns_token_without_password_hash(client):
    register_response = client.post(
        "/auth/register",
        json={
            "username": "alice",
            "email": "alice@example.com",
            "password": "StrongPass123",
        },
    )
    assert register_response.status_code == 201
    user_data = register_response.json()
    assert user_data["username"] == "alice"
    assert "hashed_password" not in user_data
    assert "password" not in user_data

    login_response = client.post(
        "/auth/login", json={"username": "alice", "password": "StrongPass123"}
    )
    assert login_response.status_code == 200
    assert login_response.json()["token_type"] == "bearer"
    assert login_response.json()["access_token"]


def test_duplicate_registration_is_rejected(client):
    payload = {
        "username": "alice",
        "email": "alice@example.com",
        "password": "StrongPass123",
    }
    assert client.post("/auth/register", json=payload).status_code == 201
    assert client.post("/auth/register", json=payload).status_code == 409
