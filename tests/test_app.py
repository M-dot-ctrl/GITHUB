"""Short tests for QR Roll Call. Run with: pytest"""
import pytest

import app as my_app


@pytest.fixture
def client(tmp_path):
    my_app.DATABASE = str(tmp_path / "test.db")  # use an empty test database
    client = my_app.app.test_client()
    client.post("/", data={"class_name": "Python"})  # create the class first
    return client


def check_in(client, student_id, name="Min"):
    return client.post("/checkin/Python", data={"student_id": student_id, "name": name})


def test_create_class(client):
    response = client.post("/", data={"class_name": "Python"})
    assert response.status_code == 302
    page = client.get("/class/Python")
    assert page.status_code == 200
    assert b"Download CSV" in page.data
    assert b"Python" in client.get("/").data  # the class is listed on the home page


def test_check_in(client):
    response = check_in(client, "S001")
    assert b"You are checked in" in response.data


def test_duplicate_is_blocked(client):
    check_in(client, "S001")
    response = check_in(client, "S001")
    assert b"already checked in" in response.data


def test_csv_download(client):
    check_in(client, "S001", "Min Thway")
    response = client.get("/class/Python/csv")
    assert response.mimetype == "text/csv"
    assert b"Python,S001,Min Thway" in response.data


def test_unknown_class_shows_404(client):
    response = client.get("/class/NoSuchClass")
    assert response.status_code == 404
    assert b"not found" in response.data
