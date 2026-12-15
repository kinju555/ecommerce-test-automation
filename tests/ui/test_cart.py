"""UI test for adding a product to the cart (Automation Exercise test case 12)."""
import pytest

from pages.cart_page import CartPage
from pages.products_page import ProductsPage


@pytest.mark.ui
@pytest.mark.smoke
def test_added_product_appears_in_cart(driver):
    products = ProductsPage(driver).load()

    added_name = products.add_first_product_to_cart()

    cart = CartPage(driver)
    assert added_name in cart.product_names()
