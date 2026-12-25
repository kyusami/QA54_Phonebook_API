import uuid
from dataclasses import asdict

import pytest
import requests

from config import API_BASE_URL


def test_get_contacts_without_token():
    response = requests.get(f"{API_BASE_URL}/v1/contacts")
    assert response.status_code == 403

def test_get_contacts_with_valid_token(auth_headers):
    response = requests.get(f"{API_BASE_URL}/v1/contacts", headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert "contacts" in body
    assert isinstance(body["contacts"], list)


# def test_get_contacts_with_invalid_token(auth_token):
#     auth_token_invalid = f"{auth_token}qwer"
#     response = requests.get(f"{API_BASE_URL}/v1/contacts", {"Authorization": f"Bearer {auth_token_invalid}"})
#     assert response.status_code == 401

@pytest.mark.parametrize(
    "field, bad_field",
    [
        pytest.param("name", "", id="empty_name"),
        pytest.param("lastName", "", id="empty_last_name"),
        pytest.param("address", "", id="empty_address"),
        pytest.param("phone", "12345", id="phone_is_too_short"),
        pytest.param("phone", "12345678901234567890", id="phone_is_too_long"),
        pytest.param("phone", "123456qwerty", id="invalid_phone_with_latters"),
        pytest.param("phone", "  123  +456", id="invalid_phone_with_spaces"),
        pytest.param("email", "testgm.com", id="email_without_@")
    ]
)
def test_add_contact_with_bad_field(auth_headers, contact_data, field, bad_field):
    payload = asdict(contact_data)
    payload[field] = bad_field
    response = requests.post(f"{API_BASE_URL}/v1/contacts", headers=auth_headers, json=payload)
    assert response.status_code == 400
    assert field in response.json()["message"]


@pytest.mark.parametrize(
    "field, bad_field",
    [
        pytest.param("name", "", id="empty_name"),
        pytest.param("lastName", "", id="empty_last_name"),
        pytest.param("address", "", id="empty_address"),
        pytest.param("phone", "12345", id="phone_is_too_short"),
        pytest.param("phone", "12345678901234567890", id="phone_is_too_long"),
        pytest.param("phone", "123456qwerty", id="invalid_phone_with_latters"),
        pytest.param("phone", "  123  +456", id="invalid_phone_with_spaces"),
        pytest.param("email", "testgm.com", id="email_without_@")
    ]
)
def test_update_contact_with_bad_fields(auth_headers, created_contact, field, bad_field):
    created_contact[field] = bad_field
    response = requests.post(f"{API_BASE_URL}/v1/contacts", headers=auth_headers, json=created_contact)
    assert response.status_code == 400
    assert field in response.json()["message"]

@pytest.mark.parametrize(
    "missing_fields",[
        "id", "name", "lastName", "address"
    ]
)
def test_update_contact_with_required_fields(auth_headers, created_contact, missing_fields):
    del created_contact[missing_fields]
    response = requests.put(f"{API_BASE_URL}/v1/contacts", headers=auth_headers, json=created_contact)
    assert response.status_code == 400
    assert missing_fields in response.json()["message"]

def test_update_contact_without_token(created_contact):
    response = requests.put(f"{API_BASE_URL}/v1/contacts", json=created_contact)
    assert response.status_code == 403


def test_add_contact(auth_headers, contact_data):
    new_contact = asdict(contact_data)


# def test_add_contact(auth_headers):
#     new_contact= {
#         "name": "John",
#         "lastName": "Doe",
#         "email": "test@gg.com",
#         "phone": "053123456789",
#         "address": "123, street",
#         "description": "QA"
#     }
    response = requests.post(f"{API_BASE_URL}/v1/contacts", headers=auth_headers, json=new_contact)
    assert response.status_code == 200
    assert "Contact" in response.json()["message"]

    # list_of_contacts = requests.get(f"{API_BASE_URL}/v1/contacts", headers=auth_headers).json()["contacts"]
    # new_contact['id'] = response.json()['message'][23:]
    #
    #
    # assert new_contact in list_of_contacts
    #
    # def test_add_contact(auth_headers):
    #     new_contact = {
    #         "name": "Kristina",
    #         "lastName": "Tomash",
    #         "email": "test123432@gm.com",
    #         "phone": "0557736277",
    #         "address": "Haifa",
    #         "description": "QA"
    #     }
    #
    #     response = requests.post(
    #         f"{API_BASE_URI}/v1/contacts",
    #         json=new_contact,
    #         headers=auth_headers
    #     )
    #
    #     assert response.status_code == 200
    #
    #     body = response.json()
    #     assert 'message' in body
    #     assert 'Contact was added!' in body['message']
    #
    #     new_contact['id'] = body['message'][23:]
    #     response = requests.get(f"{API_BASE_URI}/v1/contacts", headers=auth_headers)
    #     contacts = response.json()['contacts']
    #
    #     assert new_contact in contacts
@pytest.mark.parametrize(
    "auth_token",
    [
        pytest.param("Bearer token", id="Bearer token"),
        pytest.param("12345qeqda", id="Broken bearer token"),
        pytest.param("Bearer ", id="empty token"),
        pytest.param("Basic 1234563fdgfc", id="broken basic token")
    ]
)
def test_get_contact_with_format_token(auth_token):
    response = requests.get(f"{API_BASE_URL}/v1/contacts", headers={"Authorization": auth_token})
    assert response.status_code == 401
    assert "message" in response.json()

@pytest.mark.parametrize(
    "req_fields",[
        "name", "lastName", "address"
    ]
)
def test_add_contact_with_required_fields(auth_headers, contact_data, req_fields):
    payload = asdict(contact_data)
    del payload[req_fields]
    response = requests.post(f"{API_BASE_URL}/v1/contacts", headers=auth_headers, json=payload)
    assert response.status_code == 400
    assert req_fields in response.json()["message"]

def test_add_contact_without_token(contact_data):
    response = requests.post(f"{API_BASE_URL}/v1/contacts", json=asdict(contact_data))
    assert response.status_code == 403

def test_delete_contact_positive(auth_headers, created_contact):
    response = requests.delete(f"{API_BASE_URL}/v1/contacts/{created_contact["id"]}", headers=auth_headers)
    assert response.status_code == 200
    contacts_list = requests.get(f"{API_BASE_URL}/v1/contacts", headers=auth_headers)
    # contacts_ids = [contact.id for contact in contacts_list.json()]
    contacts_ids = [c["id"] for c in contacts_list.json()["contacts"]]
    # contacts_ids = []
    # for c in contacts_list.json()["contacts"]:
    #     contacts_ids.append(c["id"])
    assert created_contact["id"] not in contacts_ids

def test_delete_contact_non_existing_id(auth_headers, created_contact):
    response = requests.delete(f"{API_BASE_URL}/v1/contacts/{uuid.uuid4()}", headers=auth_headers)
    assert response.status_code == 400
    assert "not found" in response.json()["message"]

def test_delete_contact_without_token(created_contact):
    response = requests.delete(f"{API_BASE_URL}/v1/contacts/{created_contact["id"]}")
    assert response.status_code == 403