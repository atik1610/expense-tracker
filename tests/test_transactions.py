"""Transaction CRUD, authorization, and filtering tests."""

from tests.conftest import register_and_login


def sample_transaction(**overrides):
    data = {
        "title": "Lunch",
        "amount": 250.0,
        "type": "expense",
        "category": "Food",
        "date": "2026-12-28",
    }
    data.update(overrides)
    return data


def test_create_transaction(client, auth_headers):
    response = client.post("/transactions", json=sample_transaction(), headers=auth_headers)
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Lunch"
    assert body["amount"] == 250.0
    assert body["owner_id"] > 0


def test_get_all_transactions_returns_only_current_users_rows(client, auth_headers):
    created = client.post("/transactions", json=sample_transaction(), headers=auth_headers)
    assert created.status_code == 201

    other_token = register_and_login(client, "bob", "bob@example.com")
    other_headers = {"Authorization": f"Bearer {other_token}"}
    other_created = client.post(
        "/transactions", json=sample_transaction(title="Salary", type="income", amount=30000),
        headers=other_headers,
    )
    assert other_created.status_code == 201

    response = client.get("/transactions", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Lunch"


def test_get_specific_transaction_and_hide_another_users_transaction(client, auth_headers):
    created = client.post("/transactions", json=sample_transaction(), headers=auth_headers)
    transaction_id = created.json()["id"]
    assert client.get(f"/transactions/{transaction_id}", headers=auth_headers).status_code == 200

    other_token = register_and_login(client, "bob", "bob@example.com")
    other_headers = {"Authorization": f"Bearer {other_token}"}
    assert client.get(f"/transactions/{transaction_id}", headers=other_headers).status_code == 404
    assert client.get("/transactions/99999", headers=auth_headers).status_code == 404


def test_update_transaction(client, auth_headers):
    created = client.post("/transactions", json=sample_transaction(), headers=auth_headers)
    transaction_id = created.json()["id"]
    updated_data = sample_transaction(
        title="Monthly groceries", amount=1800, category="Groceries", date="2026-12-27"
    )
    response = client.put(
        f"/transactions/{transaction_id}", json=updated_data, headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Monthly groceries"
    assert response.json()["amount"] == 1800


def test_delete_transaction(client, auth_headers):
    created = client.post("/transactions", json=sample_transaction(), headers=auth_headers)
    transaction_id = created.json()["id"]
    response = client.delete(f"/transactions/{transaction_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["message"] == "Transaction deleted successfully"
    assert client.get(f"/transactions/{transaction_id}", headers=auth_headers).status_code == 404
    assert client.delete("/transactions/99999", headers=auth_headers).status_code == 404


def test_filter_transactions_by_query_parameters(client, auth_headers):
    client.post("/transactions", json=sample_transaction(), headers=auth_headers)
    client.post(
        "/transactions",
        json=sample_transaction(title="Transport", amount=120, category="Transport"),
        headers=auth_headers,
    )
    client.post(
        "/transactions",
        json=sample_transaction(title="Salary", amount=30000, type="income", category="Job"),
        headers=auth_headers,
    )

    response = client.get(
        "/transactions/filter?type=expense&category=Food&minimum_amount=100&maximum_amount=5000",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Lunch"


def test_transaction_validation_and_authentication(client, auth_headers):
    invalid_amount = client.post(
        "/transactions", json=sample_transaction(amount=0), headers=auth_headers
    )
    invalid_type = client.post(
        "/transactions", json=sample_transaction(type="transfer"), headers=auth_headers
    )
    no_token = client.get("/transactions")
    assert invalid_amount.status_code == 422
    assert invalid_type.status_code == 422
    assert no_token.status_code == 401
