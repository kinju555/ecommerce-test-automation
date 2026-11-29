"""Central settings for the whole test suite."""
import os

BASE_URL = "https://automationexercise.com"
API_URL = f"{BASE_URL}/api"

# Run the browser without a window when HEADLESS=1 (used on GitHub Actions).
HEADLESS = os.getenv("HEADLESS", "0") == "1"

# How long Selenium waits for an element before failing (seconds).
DEFAULT_TIMEOUT = 10
