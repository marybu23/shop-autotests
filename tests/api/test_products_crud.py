from decimal import Decimal

import pytest


@pytest.mark.api
@pytest.mark.smoke
def test_create_product(products_api, created_product):
    # Arrange
    product_id = created_product["product_id"]
    expected = created_product["data"]

    # Act
    response = products_api.get_product_by_id(product_id)

    # Assert
    assert response.status_code == 200

    actual = response.json()

    assert actual["product_id"] == product_id
    assert actual["name"] == expected["name"]
    assert actual["description"] == expected["description"]
    assert actual["category"] == expected["category"]
    assert actual["manufacturer"] == expected["manufacturer"]
    assert actual["imageUrl"] == expected["imageUrl"]

    assert Decimal(actual["price"]) == Decimal(
        str(expected["price"])
    )

    assert actual["freeShipping"] == int(
        expected["freeShipping"]
    )


@pytest.mark.api
@pytest.mark.regression
def test_patch_product(products_api, created_product):
    # Arrange
    product_id = created_product["product_id"]

    response = products_api.get_product_by_id(product_id)
    assert response.status_code == 200

    original_product = response.json()

    # Act
    response = products_api.patch_product(
        product_id,
        {"price": 150}
    )

    # Assert
    assert response.status_code == 200

    response = products_api.get_product_by_id(product_id)
    assert response.status_code == 200

    updated_product = response.json()

    assert Decimal(updated_product["price"]) == Decimal("150")

    for field in original_product:
        if field != "price":
            assert updated_product[field] == original_product[field], (
                f"Unexpected change in field: {field}"
            )


@pytest.mark.api
@pytest.mark.regression
def test_delete_product(products_api, created_product):
    # Arrange
    product_id = created_product["product_id"]

    # Act
    response = products_api.delete_product(product_id)

    # Assert
    assert response.status_code == 200
    assert response.text == "Товар удалён"

    response = products_api.get_product_by_id(product_id)

    assert response.status_code == 404
    assert response.text == "Товар с таким ID не найден"