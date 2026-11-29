"""Shared actions that every page object can use."""
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.config import BASE_URL, DEFAULT_TIMEOUT


class BasePage:
    # Cookie/consent pop-up that the site shows to visitors from the EU.
    CONSENT_BUTTON = (By.CSS_SELECTOR, "button.fc-cta-consent")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, DEFAULT_TIMEOUT)

    def open(self, path=""):
        self.driver.get(f"{BASE_URL}{path}")
        self.accept_consent_if_shown()

    def accept_consent_if_shown(self):
        """Click 'Consent' on the cookie pop-up if it appears (short wait only)."""
        try:
            button = WebDriverWait(self.driver, 3).until(
                EC.element_to_be_clickable(self.CONSENT_BUTTON)
            )
            button.click()
        except TimeoutException:
            pass  # no pop-up shown, nothing to do

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        self.wait.until(EC.presence_of_all_elements_located(locator))
        return self.driver.find_elements(*locator)

    def click(self, locator):
        """Click an element. If an ad covers it, fall back to a JavaScript click."""
        element = self.wait.until(EC.element_to_be_clickable(locator))
        try:
            element.click()
        except ElementClickInterceptedException:
            self.driver.execute_script("arguments[0].click();", element)

    def type(self, locator, text):
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def text_of(self, locator):
        return self.find(locator).text
