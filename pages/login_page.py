"""Page object for the 'Signup / Login' page (/login)."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/login"

    EMAIL_INPUT = (By.CSS_SELECTOR, "input[data-qa='login-email']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[data-qa='login-password']")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button[data-qa='login-button']")
    ERROR_MESSAGE = (By.XPATH, "//form[@action='/login']/p")
    LOGGED_IN_AS = (By.XPATH, "//a[contains(., 'Logged in as')]")

    def load(self):
        self.open(self.PATH)
        return self

    def login(self, email, password):
        self.type(self.EMAIL_INPUT, email)
        self.type(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)

    def error_text(self):
        return self.text_of(self.ERROR_MESSAGE)

    def logged_in_text(self):
        return self.text_of(self.LOGGED_IN_AS)
