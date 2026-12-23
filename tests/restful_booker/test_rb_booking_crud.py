"""Restful Booker: create, read, update and delete a booking (CRUD)."""
import pytest
from jsonschema import validate

from utils.restful_booker_client import new_booking
from utils.restful_booker_schemas import (
    BOOKING_IDS_SCHEMA,
    BOOKING_SCHEMA,
    CREATE_BOOKING_RESPONSE_SCHEMA,
)

pytestmark = [pytest.mark.api, pytest.mark.restful_booker]


@pytest.mark.smoke
def test_create_booking_returns_saved_data(rb, token):
    data = new_booking()

    response = rb.create_booking(data)

    assert response.status_code == 200
    body = response.json()
    validate(instance=body, schema=CREATE_BOOKING_RESPONSE_SCHEMA)
    assert body["booking"] == data
    rb.delete_booking(body["bookingid"], token)  # clean up


@pytest.mark.regression
def test_get_booking_returns_created_booking(rb, booking):
    booking_id, data = booking

    response = rb.get_booking(booking_id)

    assert response.status_code == 200
    validate(instance=response.json(), schema=BOOKING_SCHEMA)
    assert response.json() == data


@pytest.mark.regression
def test_search_by_first_name_finds_booking(rb, booking):
    booking_id, data = booking

    response = rb.get_booking_ids(firstname=data["firstname"])

    assert response.status_code == 200
    validate(instance=response.json(), schema=BOOKING_IDS_SCHEMA)
    assert booking_id in [item["bookingid"] for item in response.json()]


@pytest.mark.regression
def test_update_booking_replaces_all_fields(rb, token, booking):
    booking_id, data = booking
    updated = {**data, "totalprice": 220, "additionalneeds": "Late checkout"}

    response = rb.update_booking(booking_id, updated, token)

    assert response.status_code == 200
    assert response.json() == updated
    # Read it again to prove the change was saved
    assert rb.get_booking(booking_id).json() == updated


@pytest.mark.regression
def test_partial_update_changes_only_given_field(rb, token, booking):
    booking_id, data = booking

    response = rb.partial_update_booking(booking_id, {"lastname": "Updated"}, token)

    assert response.status_code == 200
    assert response.json() == {**data, "lastname": "Updated"}


@pytest.mark.smoke
def test_delete_booking_then_it_is_gone(rb, token, booking):
    booking_id, _ = booking

    response = rb.delete_booking(booking_id, token)

    # Restful Booker answers 201 Created for a successful delete (a documented quirk)
    assert response.status_code == 201
    assert rb.get_booking(booking_id).status_code == 404
