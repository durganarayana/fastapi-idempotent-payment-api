import pytest
from fastapi.testclient import TestClient
from main import app, init_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    init_db()


def test_new_payment():
    response = client.post(
        "/pay",
        json={"amount": 100.0},
        headers={"Idempotency-Key": "key-test-1"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["amount"] == 100.0
    assert data["idempotency_key"] == "key-test-1"


def test_duplicate_request():
    headers = {"Idempotency-Key": "key-test-duplicate"}
    first = client.post("/pay", json={"amount": 250.0}, headers=headers)
    second = client.post("/pay", json={"amount": 250.0}, headers=headers)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()


def test_different_idempotency_keys():
    res1 = client.post(
        "/pay",
        json={"amount": 50.0},
        headers={"Idempotency-Key": "key-unique-a"},
    )
    res2 = client.post(
        "/pay",
        json={"amount": 75.0},
        headers={"Idempotency-Key": "key-unique-b"},
    )

    assert res1.status_code == 200
    assert res2.status_code == 200
    assert res1.json()["idempotency_key"] != res2.json()["idempotency_key"]
