import os
import uuid

import pytest

from api.booking_client import BookingClient

API_BASE_URL = os.getenv("API_BASE_URL", "https://restful-booker.herokuapp.com")

# Public practice credentials from the Restful Booker documentation
API_USERNAME = "admin"
API_PASSWORD = "password123"


@pytest.fixture(scope="session")
def client():
    return BookingClient(API_BASE_URL)


@pytest.fixture(scope="session")
def token(client):
    return client.request_token(API_USERNAME, API_PASSWORD).json()["token"]


@pytest.fixture
def booking_data():
    """A valid booking with a unique last name, so tests never find each other's data."""
    return {
        "firstname": "Aino",
        "lastname": f"Test-{uuid.uuid4().hex[:8]}",
        "totalprice": 120,
        "depositpaid": True,
        "bookingdates": {"checkin": "2027-06-01", "checkout": "2027-06-05"},
        "additionalneeds": "Breakfast",
    }


@pytest.fixture
def booking_id(client, token, booking_data):
    """Creates a booking for the test and removes it afterwards."""
    new_id = client.create(booking_data).json()["bookingid"]
    yield new_id
    client.delete(new_id, token)
