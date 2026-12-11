import pytest

from decimal import Decimal

from config import BASE_URL, TIMEOUT


@pytest.fixture
def catalog_product(cart_api):
    response = cart_api.session.get(
        f"{BASE_URL}/products",
        timeout=TIMEOUT
    )

    assert response.status_code == 200

    products = response.json()

    assert products, "Product catalog is empty"

    return products[0]


@pytest.fixture
def cart_item(cart_api, catalog_product):
    response = cart_api.add_product(
        catalog_product["product_id"],
        quantity=2
    )

    assert response.status_code == 200, response.text

    response = cart_api.get_cart()

    assert response.status_code == 200

    items = response.json()

    assert len(items) == 1

    return items[0]


@pytest.mark.api
@pytest.mark.regression
def test_get_empty_cart(cart_api):
    response = cart_api.get_cart()

    assert response.status_code == 404
    assert response.json()["message"] == "Корзина пуста"


@pytest.mark.api
@pytest.mark.smoke
def test_add_product_to_cart(cart_api, catalog_product):
    # Act
    response = cart_api.add_product(
        catalog_product["product_id"],
        quantity=2
    )

    # Assert
    assert response.status_code == 200, response.text

    response = cart_api.get_cart()

    assert response.status_code == 200

    items = response.json()

    assert len(items) == 1

    item = items[0]

    assert item["product_id"] == catalog_product["product_id"]
    assert item["name"] == catalog_product["name"]
    assert item["quantity"] == 2

    assert Decimal(item["price"]) == Decimal(
        catalog_product["price"]
    )

    assert item["imageUrl"] == catalog_product["imageUrl"]


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "quantity",
    [
        pytest.param(1, id="decrease"),
        pytest.param(5, id="increase")
    ]
)
def test_update_cart_quantity(cart_api, cart_item, quantity):
    # Arrange
    cart_item_id = cart_item["cart_item_id"]

    # Act
    response = cart_api.update_quantity(
        cart_item_id,
        quantity
    )

    # Assert
    assert response.status_code == 200, response.text

    response = cart_api.get_cart()

    assert response.status_code == 200

    items = response.json()

    assert len(items) == 1
    assert items[0]["cart_item_id"] == cart_item_id
    assert items[0]["quantity"] == quantity

    assert items[0]["product_id"] == cart_item["product_id"]


@pytest.mark.api
@pytest.mark.smoke
def test_delete_product_from_cart(cart_api, cart_item):
    # Act
    response = cart_api.delete_product(
        cart_item["cart_item_id"]
    )

    # Assert
    assert response.status_code == 200, response.text

    response = cart_api.get_cart()

    assert response.status_code == 404
    assert response.json()["message"] == "Корзина пуста"


@pytest.mark.api
@pytest.mark.regression
def test_update_deleted_cart_item(cart_api, cart_item):
    # Arrange
    cart_item_id = cart_item["cart_item_id"]

    response = cart_api.delete_product(cart_item_id)

    assert response.status_code == 200

    # Act
    response = cart_api.update_quantity(
        cart_item_id,
        quantity=3
    )

    # Assert
    assert response.status_code == 404, response.text


@pytest.mark.api
@pytest.mark.regression
def test_delete_cart_item_twice(cart_api, cart_item):
    # Arrange
    cart_item_id = cart_item["cart_item_id"]

    response = cart_api.delete_product(cart_item_id)

    assert response.status_code == 200

    # Act
    response = cart_api.delete_product(cart_item_id)

    # Assert
    assert response.status_code == 404, response.text


@pytest.mark.api
@pytest.mark.regression
def test_get_cart_without_auth(unauthorized_cart_api):
    response = unauthorized_cart_api.get_cart()

    assert response.status_code == 401, response.text


@pytest.mark.api
@pytest.mark.regression
def test_add_product_without_auth(
    unauthorized_cart_api,
    catalog_product
):
    response = unauthorized_cart_api.add_product(
        catalog_product["product_id"],
        quantity=1
    )

    assert response.status_code == 401, response.text


@pytest.mark.api
@pytest.mark.regression
def test_update_cart_without_auth(
    unauthorized_cart_api,
    cart_item
):
    response = unauthorized_cart_api.update_quantity(
        cart_item["cart_item_id"],
        quantity=3
    )

    assert response.status_code == 401, response.text


@pytest.mark.api
@pytest.mark.regression
def test_delete_cart_without_auth(
    unauthorized_cart_api,
    cart_item
):
    response = unauthorized_cart_api.delete_product(
        cart_item["cart_item_id"]
    )

    assert response.status_code == 401, response.text