"""UI tests for the product list and search (Automation Exercise test case 9)."""
import pytest

from pages.products_page import ProductsPage


@pytest.mark.ui
@pytest.mark.smoke
def test_products_page_lists_products(driver):
    page = ProductsPage(driver).load()

    assert len(page.product_names()) > 0


@pytest.mark.ui
@pytest.mark.regression
def test_search_returns_matching_products(driver):
    page = ProductsPage(driver).load()

    page.search("Top")

    assert page.results_title().upper() == "SEARCHED PRODUCTS"
    names = page.product_names()
    assert names, "Search returned no products"
    assert any("top" in name.lower() for name in names)
