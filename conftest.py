import pytest

from api.products_api import ProductsAPI


@pytest.fixture
def products_api():
    client = ProductsAPI()
    yield client
    client.close()


@pytest.fixture
def products_response(products_api):
    return products_api.get_products()


@pytest.fixture
def products(products_response):
    assert products_response.status_code == 200
    return products_response.json()