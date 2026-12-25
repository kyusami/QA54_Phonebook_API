from dataclasses import asdict

import pytest
import requests

from config import TEST_USER_EMAIL, TEST_USER_PASSWORD, API_BASE_URL
from models.user import User


def test_login_with_valid_data():
    payload = {
        "username": TEST_USER_EMAIL,
        "password": TEST_USER_PASSWORD
    }

    response = requests.post(f"{API_BASE_URL}/v1/user/login/usernamepassword", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert "token" in body
    assert len(body["token"]) > 0
    assert "application/json" in response.headers['content-type']

@pytest.mark.parametrize(
    "username, password",
    [pytest.param("TEST_USER_EMAIL", "Aa1234", id="invalid_password"),
     pytest.param("TEST_USER_EMAIL", "", id="empty_password"),
     pytest.param("testgg.com", TEST_USER_PASSWORD, id="invalid_email"),
     pytest.param("", TEST_USER_PASSWORD, id="empty_email")]
)
def test_login_with_invalid_credentials(username, password):
    payload = asdict(User(username=username, password=password))
    response = requests.post(f"{API_BASE_URL}/v1/user/login/usernamepassword", json=payload)
    assert response.status_code == 401
    assert "incorrect" in response.json()["message"]

def test_login_with_unregistered_user(new_user):
    payload = asdict(new_user)
    response = requests.post(f"{API_BASE_URL}/v1/user/login/usernamepassword", json=payload)
    assert response.status_code == 401
    assert "incorrect" in response.json()["message"]
    assert response.json()["error"] == "Unauthorized"