"""Shared pytest fixtures: browser, API client and a temporary test user."""
import os

import pytest
from selenium import webdriver

from utils.api_client import ApiClient, new_test_user
from utils.config import HEADLESS


@pytest.fixture
def driver(request):
    """Start Chrome before a UI test and close it afterwards.

    Selenium Manager (built into Selenium 4.6+) downloads the right
    ChromeDriver automatically, so no manual driver setup is needed.
    """
    options = webdriver.ChromeOptions()
    if HEADLESS:
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1366,900")

    browser = webdriver.Chrome(options=options)
    yield browser

    # Save a screenshot if the test failed, to help with debugging.
    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        os.makedirs("screenshots", exist_ok=True)
        browser.save_screenshot(f"screenshots/{request.node.name}.png")
    browser.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Remember each test's result so the driver fixture can see it."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.fixture(scope="session")
def api():
    return ApiClient()


@pytest.fixture
def test_user(api):
    """Create a fresh user through the API, and delete it after the test.

    Using the API for setup keeps UI tests fast and independent of each other.
    """
    user = new_test_user()
    created = api.create_account(user)
    assert created["responseCode"] == 201, created
    yield user
    api.delete_account(user["email"], user["password"])
