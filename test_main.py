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


def test_secure_authorized():
    response = client.get("/secure", headers={"api-key": "mysecretkey"})
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the secure endpoint!"}


def test_secure_unauthorized():
    response = client.get("/secure", headers={"api-key": "wrongkey"})
    assert response.status_code == 401
