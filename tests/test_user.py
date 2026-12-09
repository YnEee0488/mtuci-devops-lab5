from copy import deepcopy
import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.fake_db import db

client = TestClient(app)
users = [
    {"id": 1, "name": "Ivan Ivanov", "email": "i.i.ivanov@mail.com"},
    {"id": 2, "name": "Petr Petrov", "email": "p.p.petrov@mail.com"},
]

@pytest.fixture(autouse=True)
def reset_database():
    before_users, before_id = deepcopy(db._users), db._id
    db._users, db._id = deepcopy(users), 2
    yield
    db._users, db._id = before_users, before_id

def test_get_existed_user():
    response = client.get("/api/v1/user", params={"email": users[0]["email"]})
    assert response.status_code == 200
    assert response.json() == users[0]

def test_get_unexisted_user():
    response = client.get("/api/v1/user", params={"email": "absent@example.org"})
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}

def test_create_user_with_valid_email():
    payload = {"name": "Egor Kornilov", "email": "egor@example.org"}
    response = client.post("/api/v1/user", json=payload)
    assert response.status_code == 201
    assert response.json() == 3
    saved = client.get("/api/v1/user", params={"email": payload["email"]})
    assert saved.status_code == 200
    assert saved.json() == {"id": 3, **payload}

def test_create_user_with_invalid_email():
    payload = {"name": "Duplicate", "email": users[0]["email"]}
    response = client.post("/api/v1/user", json=payload)
    assert response.status_code == 409
    assert response.json() == {"detail": "User with this email already exists"}
    assert db._users == users
    assert db._id == 2

def test_delete_user():
    response = client.delete("/api/v1/user", params={"email": users[0]["email"]})
    assert response.status_code == 204
    assert response.content == b""
    deleted = client.get("/api/v1/user", params={"email": users[0]["email"]})
    assert deleted.status_code == 404
    kept = client.get("/api/v1/user", params={"email": users[1]["email"]})
    assert kept.json() == users[1]
