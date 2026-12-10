import pytest
import requests

from config import BASE_URL, TIMEOUT


@pytest.fixture
def products_response():
    return requests.get(
        f"{BASE_URL}/products",
        timeout=TIMEOUT
    )

@pytest.fixture
def products(products_response):
    assert products_response.status_code == 200
    return products_response.json()