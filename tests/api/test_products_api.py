"""API tests for products and brands (Automation Exercise APIs 1-6)."""
import pytest


@pytest.mark.api
@pytest.mark.smoke
def test_get_all_products(api):
    body = api.get_products()

    assert body["responseCode"] == 200
    assert len(body["products"]) > 0
    first = body["products"][0]
    for field in ("id", "name", "price", "brand", "category"):
        assert field in first


@pytest.mark.api
@pytest.mark.regression
def test_post_to_products_list_is_not_allowed(api):
    body = api.post_products()

    assert body["responseCode"] == 405
    assert body["message"] == "This request method is not supported."


@pytest.mark.api
@pytest.mark.smoke
def test_get_all_brands(api):
    body = api.get_brands()

    assert body["responseCode"] == 200
    assert len(body["brands"]) > 0


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize("term", ["top", "tshirt", "jean"])
def test_search_product_returns_results(api, term):
    body = api.search_product(term)

    assert body["responseCode"] == 200
    assert len(body["products"]) > 0


@pytest.mark.api
@pytest.mark.regression
def test_search_product_without_parameter_returns_400(api):
    body = api.search_product()

    assert body["responseCode"] == 400
    assert "search_product parameter is missing" in body["message"]


@pytest.mark.api
@pytest.mark.regression
def test_put_to_brands_list_is_not_allowed(api):
    body = api.put_brands()

    assert body["responseCode"] == 405
    assert body["message"] == "This request method is not supported."
