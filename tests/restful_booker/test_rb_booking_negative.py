"""Restful Booker: negative tests (missing or invalid authentication, unknown IDs)."""
import pytest

pytestmark = [pytest.mark.api, pytest.mark.restful_booker, pytest.mark.regression]


def test_update_without_token_is_forbidden(rb, booking):
    booking_id, data = booking

    response = rb.update_booking(booking_id, {**data, "totalprice": 1})

    assert response.status_code == 403


def test_update_with_invalid_token_is_forbidden(rb, booking):
    booking_id, data = booking

    response = rb.update_booking(booking_id, {**data, "totalprice": 1}, token="invalid-token")

    assert response.status_code == 403


def test_delete_without_token_is_forbidden(rb, booking):
    booking_id, _ = booking

    response = rb.delete_booking(booking_id)

    assert response.status_code == 403
    # The booking must still exist
    assert rb.get_booking(booking_id).status_code == 200


@pytest.mark.parametrize("booking_id", [999999999, 0], ids=["very-large-id", "zero"])
def test_get_non_existent_booking_returns_404(rb, booking_id):
    response = rb.get_booking(booking_id)

    assert response.status_code == 404
