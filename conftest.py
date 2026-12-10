import pytest
import requests

from config import BASE_URL, TIMEOUT


@pytest.fixture
def products_response():
    return requests.get(
        f"{BASE_URL}/products",
        timeout=TIMEOUT
    )