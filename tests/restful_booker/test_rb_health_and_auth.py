"""Restful Booker: health check and authentication."""
import pytest

pytestmark = [pytest.mark.api, pytest.mark.restful_booker]


@pytest.mark.smoke
def test_ping_returns_201(rb):
    response = rb.ping()

    # Restful Booker answers 201 Created for its health check (a documented quirk)
    assert response.status_code == 201


@pytest.mark.smoke
def test_create_token_with_valid_credentials(rb):
    response = rb.create_token()

    assert response.status_code == 200
    assert isinstance(response.json().get("token"), str)
    assert response.json()["token"]


@pytest.mark.regression
@pytest.mark.parametrize(
    "username, password",
    [("admin", "wrong-password"), ("unknown-user", "password123"), ("", "")],
    ids=["wrong-password", "unknown-user", "empty-values"],
)
def test_create_token_with_invalid_credentials_returns_no_token(rb, username, password):
    response = rb.create_token(username, password)

    # The API still answers 200, but explains the failure in the body
    assert response.status_code == 200
    body = response.json()
    assert "token" not in body
    assert body.get("reason") == "Bad credentials"
