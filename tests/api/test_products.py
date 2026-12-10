import pytest


@pytest.mark.api
@pytest.mark.smoke
def test_get_products_status_code(products_response):
    assert products_response.status_code == 200


@pytest.mark.api
def test_get_products_content_type(products_response):
    assert "application/json" in products_response.headers.get(
        "Content-Type", ""
    )


@pytest.mark.api
def test_get_products_response_type(products_response):
    assert products_response.status_code == 200
    assert isinstance(products_response.json(), list)