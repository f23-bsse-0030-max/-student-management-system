import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    db_path = tmp_path / "test_students.db"

    app = create_app({
        "TESTING": True,
        "DATABASE": str(db_path),
        "SECRET_KEY": "test-secret"
    })

    with app.test_client() as client:
        yield client


def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200


def test_add_student(client):
    response = client.post("/add", data={
        "name": "Test Student",
        "email": "test@example.com",
        "course": "Computer Engineering"
    })

    assert response.status_code == 302

    response = client.get("/")
    assert b"Test Student" in response.data


def test_edit_student(client):
    client.post("/add", data={
        "name": "Ali",
        "email": "ali@example.com",
        "course": "Computer Engineering"
    })

    response = client.post("/edit/1", data={
        "name": "Ali Updated",
        "email": "ali@example.com",
        "course": "Cloud DevOps"
    })

    assert response.status_code == 302

    response = client.get("/")
    assert b"Ali Updated" in response.data


def test_delete_student(client):
    client.post("/add", data={
        "name": "Sara",
        "email": "sara@example.com",
        "course": "Cloud Computing"
    })

    response = client.post("/delete/1")

    assert response.status_code == 302

    response = client.get("/")
    assert b"Sara" not in response.data


def test_duplicate_email(client):
    data = {
        "name": "Ali",
        "email": "same@example.com",
        "course": "Computer Engineering"
    }

    client.post("/add", data=data)

    data["name"] = "Sara"
    response = client.post("/add", data=data)

    assert response.status_code == 302

    response = client.get("/")
    assert response.data.count(b"same@example.com") == 1


def test_edit_nonexistent_student(client):
    response = client.get("/edit/999")
    assert response.status_code == 404
