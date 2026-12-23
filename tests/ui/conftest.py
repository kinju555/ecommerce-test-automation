"""All tests in this folder use automationexercise.com."""
import pytest


@pytest.fixture(autouse=True)
def automation_exercise_available(require_site_available):
    """Skip these tests with a clear reason if the site blocks this machine.

    The check itself (require_site_available) lives in the root conftest.py
    and runs only once per test run. Restful Booker tests don't use it.
    """
