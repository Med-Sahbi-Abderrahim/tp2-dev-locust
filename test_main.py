from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_addition():
    response = client.get("/addition?a=3&b=4")
    assert response.status_code == 200
    assert response.json()["result a+b="] == 7


def test_multiply():
    response = client.post("/multiply", json={"a": 3, "b": 4})
    assert response.status_code == 200
    assert response.json()["result a*b="] == 12


def test_divide():
    response = client.post("/divide", json={"a": 10, "b": 2})
    assert response.status_code == 200
    assert response.json()["result a/b="] == 5.0


def test_greeting():
    response = client.get("/greeting?name=Alice")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Hello, Alice"
    assert data["developer"] == "Dev2"
    assert "hostname" in data
    assert "IP" in data


def test_remove_item():
    response = client.delete("/remove/1")
    assert response.status_code == 200
    assert response.json() == {"message": "Item deleted", "id": 1}

    response_missing = client.delete("/remove/999")
    assert response_missing.status_code == 200
    assert response_missing.json() == {"message": "Item not found", "id": 999}


def test_update_item():
    response = client.put("/update/2", json={"name": "Updated Item"})
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 2
    assert data["updated_data"] == {"name": "Updated Item"}
    assert data["developer"] == "Dev2"


def test_secure_authorized():
    response = client.get("/secure", headers={"api-key": "mysecretkey"})
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the secure endpoint!"}


def test_secure_unauthorized():
    response = client.get("/secure", headers={"api-key": "wrongkey"})
    assert response.status_code == 401
