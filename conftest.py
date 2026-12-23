"""Shared pytest fixtures: browser, Automation Exercise API client, test user and availability check."""
import json
import os

import pytest
import requests
from selenium import webdriver

from utils.api_client import ApiClient, new_test_user
from utils.config import API_URL, HEADLESS


def site_unavailable_reason():
    """Return why automationexercise.com can't be tested from this machine, or None.

    The practice site uses bot protection. From some servers (for example
    GitHub's CI machines) it returns a challenge page instead of normal
    responses, so every test would fail with confusing errors.
    """
    try:
        response = requests.get(f"{API_URL}/productsList", timeout=20)
    except requests.RequestException as error:
        return f"automationexercise.com is not reachable: {error}"
    try:
        json.loads(response.text)
    except ValueError:
        return (f"automationexercise.com blocked this machine (HTTP {response.status_code}, "
                "bot-protection page instead of JSON). This happens on CI servers; "
                "run the tests locally.")
    return None


@pytest.fixture(scope="session")
def require_site_available():
    """Environment availability check for automationexercise.com, run once per test run.

    Used automatically by every test in tests/ui/ and tests/api/ (see the
    conftest.py in those folders). If the site blocks this machine, those tests
    are skipped with a clear reason instead of failing with misleading errors.
    Restful Booker tests don't depend on it, so they always run.
    """
    reason = site_unavailable_reason()
    if reason:
        pytest.skip(reason)


def pytest_addoption(parser):
    """Add a --browser option, e.g.  pytest --browser firefox"""
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        choices=["chrome", "firefox"],
        help="Browser to run UI tests in",
    )


def create_browser(name):
    """Start Chrome or Firefox (cross-browser testing).

    Selenium Manager (built into Selenium 4.6+) downloads the right
    driver automatically, so no manual driver setup is needed.
    """
    if name == "firefox":
        options = webdriver.FirefoxOptions()
        if HEADLESS:
            options.add_argument("-headless")
        browser = webdriver.Firefox(options=options)
        browser.set_window_size(1366, 900)
        return browser

    options = webdriver.ChromeOptions()
    # Don't load ads in the test browser. Full-page Google ads covered the page
    # and made UI tests flaky (timeouts, blocked clicks). Tests don't need ads.
    ad_domains = ["*.doubleclick.net", "*.googlesyndication.com", "*.googleadservices.com",
                  "*.adtrafficquality.google", "fundingchoicesmessages.google.com"]
    options.add_argument("--host-resolver-rules=" + ", ".join(f"MAP {d} ~NOTFOUND" for d in ad_domains))
    if HEADLESS:
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1366,900")
    return webdriver.Chrome(options=options)


@pytest.fixture
def driver(request):
    """Start a browser before a UI test and close it afterwards."""
    browser = create_browser(request.config.getoption("--browser"))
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
