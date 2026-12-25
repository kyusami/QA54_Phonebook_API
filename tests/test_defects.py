from dataclasses import asdict

import pytest
import requests

from config import API_BASE_URL


def delete_created_for_test(response, auth_headers):
    if response.status_code == 200:
        created_id = response.json()["message"].split(": ")[1]
        requests.delete(f"{API_BASE_URL}/v1/contacts/{created_id}", headers=auth_headers)

@pytest.mark.parametrize("missing_fields", ["email", "phone"])
def test_add_contact(auth_headers, contact_data, missing_fields):
    payload = asdict(contact_data)
    del payload[missing_fields]
    response = requests.post(f"{API_BASE_URL}/v1/contacts", headers=auth_headers, json=payload)
    try:
        assert response.status_code == 400
        assert missing_fields in response.json()["message"]
    finally:
        delete_created_for_test(response, auth_headers)

#returns 200
def test_duplicate_contact(auth_headers, created_contact, contact_data):
    payload = created_contact.copy()
    response = requests.post(f"{API_BASE_URL}/v1/contacts", headers=auth_headers, json=payload)
    try:
        assert response.status_code == 400
    finally:
        if response.status_code == 200:
            delete_created_for_test(response, auth_headers)