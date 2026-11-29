"""UI tests for logging in (Automation Exercise test cases 2 and 3)."""
import pytest

from pages.login_page import LoginPage


@pytest.mark.ui
def test_login_with_valid_credentials(driver, test_user):
    page = LoginPage(driver).load()

    page.login(test_user["email"], test_user["password"])

    assert test_user["name"] in page.logged_in_text()


@pytest.mark.ui
def test_login_with_wrong_password_shows_error(driver, test_user):
    page = LoginPage(driver).load()

    page.login(test_user["email"], "wrong-password")

    assert page.error_text() == "Your email or password is incorrect!"
