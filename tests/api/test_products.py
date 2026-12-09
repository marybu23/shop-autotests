import pytest
import requests

BASE_URL = "https://qa.demoshopping.ru"


@pytest.mark.api
@pytest.mark.smoke
def test_get_products_status_code():
    response = requests.get(f"{BASE_URL}/products", timeout=10)

    assert response.status_code == 200


@pytest.mark.api
def test_get_products_content_type():
    response = requests.get(f"{BASE_URL}/products", timeout=10)

    assert "application/json" in response.headers["Content-Type"]


@pytest.mark.api
def test_get_products_response_type():
    response = requests.get(f"{BASE_URL}/products", timeout=10)

    assert response.status_code == 200
    assert isinstance(response.json(), list)