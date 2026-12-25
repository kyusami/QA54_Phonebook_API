import uuid
from dataclasses import asdict

import pytest
import requests

from config import API_BASE_URL
from models.user import User


def test_registration_positive(new_user):
    payload = asdict(new_user)

    response = requests.post(f"{API_BASE_URL}/v1/user/registration/usernamepassword", json=payload)
    assert response.status_code == 200
    assert "token" in response.json()
    assert len(response.json()["token"]) > 0

def test_registration_invalid_email():
    payload = asdict(User(username="testgg.com",password="Aa_1234!"))
    response = requests.post(f"{API_BASE_URL}/v1/user/registration/usernamepassword", json=payload)
    assert response.status_code == 400
    assert "username" in response.json()["message"]
    assert response.json()["status"] == 400
    assert response.json()["error"] == "Bad Request"

def test_registration_invalid_password(new_user):
    payload = asdict(new_user)
    response = requests.post(f"{API_BASE_URL}/v1/user/registration/usernamepassword", json=payload)
    assert response.status_code == 400
    assert "password" in response.json()["message"]
    assert response.json()["status"] == 400
    assert response.json()["error"] == "Bad Request"

@pytest.mark.parametrize(
    "field,bad_value",
    [
        pytest.param("username", "testgg.com", id="username"),
        pytest.param("password", "qwertyyyyy",id="password_let"),
        pytest.param("password", "12345678", id="password_num")
    ]
)
def test_registration_invalid_value(new_user, field, bad_value):
    payload = asdict(new_user)
    payload[field] = bad_value
    response = requests.post(f"{API_BASE_URL}/v1/user/registration/usernamepassword", json=payload)
    assert response.status_code == 400
    assert field in response.json()["message"]
    assert response.json()["error"] == "Bad Request"

@pytest.mark.parametrize(
    "absent_field",
    [
        pytest.param("username", id="username"),
        pytest.param("password", id="password"),
    ]
)
def test_registration_with_absent_field(new_user, absent_field):
    payload = asdict(new_user)
    del payload[absent_field]
    response = requests.post(f"{API_BASE_URL}/v1/user/registration/usernamepassword", json=payload)
    assert response.status_code == 400
    assert absent_field in response.json()["message"]
    assert response.json()["error"] == "Bad Request"

@pytest.mark.parametrize(
    "empty_field",
    [
        pytest.param("username", id="username"),
        pytest.param("password", id="password"),
    ]
)
def test_registration_with_empty_field(new_user, empty_field):
    payload = asdict(new_user)
    payload[empty_field] = ""
    response = requests.post(f"{API_BASE_URL}/v1/user/registration/usernamepassword", json=payload)
    assert response.status_code == 400
    assert response.json()["error"] == "Bad Request"

def test_registration_with_duplicated_user(new_user):
    payload = asdict(new_user)
    first_response = requests.post(f"{API_BASE_URL}/v1/user/registration/usernamepassword", json=payload)
    assert first_response.status_code == 200
    second_response = requests.post(f"{API_BASE_URL}/v1/user/registration/usernamepassword", json=payload)
    assert second_response.status_code == 409
    assert "User already exists" in second_response.json()["message"]
    assert second_response.json()["error"] == "Conflict"
    assert second_response.json()["status"] == 409
    assert second_response.json()["path"] == "/v1/user/registration/usernamepassword"