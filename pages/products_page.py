"""Page object for the 'All Products' page (/products)."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class ProductsPage(BasePage):
    PATH = "/products"

    SEARCH_INPUT = (By.ID, "search_product")
    SEARCH_BUTTON = (By.ID, "submit_search")
    RESULTS_TITLE = (By.CSS_SELECTOR, "h2.title")
    PRODUCT_NAMES = (By.CSS_SELECTOR, ".features_items .productinfo p")
    FIRST_ADD_TO_CART = (By.CSS_SELECTOR, ".features_items .productinfo a.add-to-cart")
    VIEW_CART_LINK = (By.CSS_SELECTOR, "#cartModal a[href='/view_cart']")

    def load(self):
        self.open(self.PATH)
        return self

    def search(self, term):
        self.type(self.SEARCH_INPUT, term)
        self.click(self.SEARCH_BUTTON)

    def results_title(self):
        return self.text_of(self.RESULTS_TITLE)

    def product_names(self):
        return [p.text for p in self.find_all(self.PRODUCT_NAMES)]

    def add_first_product_to_cart(self):
        """Add the first product, then open the cart from the pop-up."""
        name = self.product_names()[0]
        self.click(self.FIRST_ADD_TO_CART)
        self.click(self.VIEW_CART_LINK)
        return name
