import pytest


@pytest.mark.api
@pytest.mark.smoke
def test_get_product_by_id(products_api, products):
    # Arrange
    assert isinstance(products, list)
    assert products, "Product list is empty"

    expected_product = products[0]
    product_id = expected_product["product_id"]

    # Act
    response = products_api.get_product_by_id(product_id)

    # Assert
    assert response.status_code == 200

    actual_product = response.json()

    assert isinstance(actual_product, dict)
    assert actual_product["product_id"] == product_id
    assert actual_product == expected_product


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "product_id",
    [
        pytest.param(0, id="zero_id"),
        pytest.param(-1, id="negative_id"),
        pytest.param(999999999999, id="nonexistent_id")
    ]
)
def test_get_nonexistent_product(products_api, product_id):
    # Act
    response = products_api.get_product_by_id(product_id)

    # Assert
    assert response.status_code == 404
    assert response.text == "Товар с таким ID не найден"


@pytest.mark.api
@pytest.mark.regression
def test_get_product_with_string_id(products_api):
    # Arrange
    product_id = "abc"

    # Act
    response = products_api.get_product_by_id(product_id)

    # Assert
    assert response.status_code == 400
    assert response.text == "Неверный формат ID"


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.xfail(
    reason="BUG-004: fractional product ID is accepted",
    strict=True,
    raises=AssertionError
)
def test_get_product_with_fractional_id(products_api):
    # Arrange
    product_id = "1.5"

    # Act
    response = products_api.get_product_by_id(product_id)

    # Assert
    assert response.status_code == 400