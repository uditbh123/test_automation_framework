import pytest


def test_valid_login_returns_token(client):
    response = client.request_token("admin", "password123")

    assert response.status_code == 200
    assert response.json()["token"]


def test_wrong_password_returns_no_token(client):
    response = client.request_token("admin", "wrong")

    assert "token" not in response.json()
    assert response.json()["reason"] == "Bad credentials"


def test_created_booking_can_be_read_back(client, booking_id, booking_data):
    response = client.get(booking_id)

    assert response.status_code == 200
    assert response.json() == booking_data


def test_booking_can_be_found_by_last_name(client, booking_id, booking_data):
    response = client.find(lastname=booking_data["lastname"])

    assert response.json() == [{"bookingid": booking_id}]


def test_update_changes_the_stored_booking(client, token, booking_id, booking_data):
    changed = {**booking_data, "totalprice": 250}

    assert client.update(booking_id, changed, token).status_code == 200
    assert client.get(booking_id).json() == changed


def test_deleted_booking_is_gone(client, token, booking_id):
    # This API answers 201, not the usual 204, to a successful delete
    assert client.delete(booking_id, token).status_code == 201
    assert client.get(booking_id).status_code == 404


@pytest.mark.parametrize("bad_token", [None, "not-a-real-token"])
def test_update_without_valid_token_is_refused(client, booking_id, booking_data, bad_token):
    response = client.update(booking_id, {**booking_data, "totalprice": 1}, bad_token)

    assert response.status_code == 403
    assert client.get(booking_id).json() == booking_data


def test_delete_without_token_is_refused(client, booking_id):
    assert client.delete(booking_id).status_code == 403
    assert client.get(booking_id).status_code == 200


def test_unknown_booking_returns_404(client):
    assert client.get(999999999).status_code == 404


@pytest.mark.parametrize("field", ["firstname", "lastname", "totalprice", "bookingdates"])
def test_booking_with_missing_field_is_rejected(client, booking_data, field):
    del booking_data[field]

    # The API answers 500 here; 400 would be correct. See "Bugs found" in the README.
    assert client.create(booking_data).status_code == 500
