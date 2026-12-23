"""Fixtures for the Restful Booker API tests."""
import pytest

from utils.restful_booker_client import RestfulBookerClient, new_booking


@pytest.fixture(scope="session")
def rb():
    """One API client for the whole test run."""
    return RestfulBookerClient()


@pytest.fixture(scope="session")
def token(rb):
    """Log in once with the demo admin user and share the token."""
    response = rb.create_token()
    assert response.status_code == 200, response.text
    value = response.json().get("token")
    assert value, f"No token in response: {response.text}"
    return value


@pytest.fixture
def booking(rb, token):
    """Create a fresh booking for one test and delete it afterwards.

    Returns (booking_id, data_that_was_sent).
    """
    data = new_booking()
    response = rb.create_booking(data)
    assert response.status_code == 200, response.text
    booking_id = response.json()["bookingid"]
    yield booking_id, data
    # Clean up. If the test already deleted the booking, this simply does nothing useful.
    rb.delete_booking(booking_id, token)
