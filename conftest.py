"""Shared pytest fixtures: browser, API client and a temporary test user."""
import os

import pytest
from selenium import webdriver

from utils.api_client import ApiClient, new_test_user
from utils.config import HEADLESS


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
