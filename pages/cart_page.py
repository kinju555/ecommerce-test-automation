"""Page object for the shopping cart (/view_cart)."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    PATH = "/view_cart"

    PRODUCT_NAMES = (By.CSS_SELECTOR, "#cart_info_table td.cart_description h4 a")

    def load(self):
        self.open(self.PATH)
        return self

    def product_names(self):
        return [a.text for a in self.find_all(self.PRODUCT_NAMES)]
