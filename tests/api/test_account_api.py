"""API tests for user accounts (Automation Exercise APIs 7, 10, 11 and 12)."""
import pytest

from utils.api_client import new_test_user


@pytest.mark.api
def test_create_login_and_delete_account(api):
    user = new_test_user()

    created = api.create_account(user)
    assert created["responseCode"] == 201
    assert created["message"] == "User created!"

    login = api.verify_login(user["email"], user["password"])
    assert login["responseCode"] == 200
    assert login["message"] == "User exists!"

    deleted = api.delete_account(user["email"], user["password"])
    assert deleted["responseCode"] == 200
    assert deleted["message"] == "Account deleted!"


@pytest.mark.api
def test_verify_login_with_unknown_user_returns_404(api):
    body = api.verify_login("nobody.unknown.123@example.com", "wrong")

    assert body["responseCode"] == 404
    assert body["message"] == "User not found!"
