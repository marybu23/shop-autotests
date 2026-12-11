from decimal import Decimal

import pytest

from selenium.webdriver.support.ui import WebDriverWait

from config import TIMEOUT
from pages.login_page import LoginPage
from pages.catalog_page import CatalogPage
from pages.cart_page import CartPage


@pytest.fixture
def authorized_catalog(driver, registered_user, cart_api):
    login_page = LoginPage(driver)
    catalog_page = CatalogPage(driver)

    login_page.open()

    login_page.login(
        registered_user["username"],
        registered_user["password"]
    )

    catalog_page.wait_until_loaded()

    assert catalog_page.is_logged_in()

    return catalog_page


@pytest.fixture
def filled_cart(driver, authorized_catalog, cart_api):
    product_id = authorized_catalog.get_product_ids()[0]

    response = cart_api.add_product(
        product_id,
        quantity=2
    )

    assert response.status_code == 200, response.text

    response = cart_api.get_cart()

    assert response.status_code == 200

    items = response.json()

    assert len(items) == 1

    item = items[0]

    cart_page = CartPage(driver)

    cart_page.open()
    cart_page.wait_until_loaded()
    cart_page.wait_for_item(item["cart_item_id"])

    return cart_page, item


@pytest.mark.ui
@pytest.mark.smoke
def test_add_product_to_cart(
    driver,
    authorized_catalog,
    cart_api
):
    # Arrange
    product_id = authorized_catalog.get_product_ids()[0]

    # Act
    authorized_catalog.add_product_to_cart(
        product_id,
        quantity=2
    )

    WebDriverWait(driver, TIMEOUT).until(
        lambda _: authorized_catalog.get_cart_count() == 2
    )

    authorized_catalog.open_cart()

    # Assert
    response = cart_api.get_cart()

    assert response.status_code == 200

    items = response.json()

    assert len(items) == 1

    item = items[0]

    assert item["product_id"] == product_id
    assert item["quantity"] == 2

    cart_page = CartPage(driver)

    cart_page.wait_for_item(item["cart_item_id"])

    assert cart_page.get_heading() == "Корзина"

    assert cart_page.get_quantity(
        item["cart_item_id"]
    ) == 2


@pytest.mark.ui
@pytest.mark.regression
def test_cart_product_details(filled_cart):
    # Arrange
    cart_page, item = filled_cart
    cart_item_id = item["cart_item_id"]

    # Assert
    assert cart_page.get_product_name(
        cart_item_id
    ) == item["name"]

    assert cart_page.get_quantity(
        cart_item_id
    ) == item["quantity"]

    assert cart_page.get_unit_price(
        cart_item_id
    ) == Decimal(item["price"])


@pytest.mark.ui
@pytest.mark.regression
def test_cart_total(filled_cart):
    # Arrange
    cart_page, item = filled_cart

    expected_total = (
        Decimal(item["price"]) * item["quantity"]
    )

    # Assert
    assert cart_page.get_total() == expected_total


@pytest.mark.ui
@pytest.mark.regression
@pytest.mark.parametrize(
    "quantity",
    [
        pytest.param(1, id="decrease"),
        pytest.param(5, id="increase")
    ]
)
def test_update_cart_quantity(
    filled_cart,
    cart_api,
    quantity
):
    # Arrange
    cart_page, item = filled_cart
    cart_item_id = item["cart_item_id"]

    expected_total = (
        Decimal(item["price"]) * quantity
    )

    # Act
    cart_page.update_quantity(
        cart_item_id,
        quantity
    )

    def quantity_is_saved(_):
        response = cart_api.get_cart()

        if response.status_code != 200:
            return False

        return any(
            cart_item["cart_item_id"] == cart_item_id
            and cart_item["quantity"] == quantity
            for cart_item in response.json()
        )

    wait = WebDriverWait(cart_page.driver, TIMEOUT)

    wait.until(
        quantity_is_saved,
        message=f"Quantity {quantity} was not saved via API"
    )

    wait.until(
        lambda _: cart_page.get_total() == expected_total,
        message=f"Cart total was not updated to {expected_total}"
    )

    wait.until(
        lambda _: cart_page.get_cart_count() == quantity,
        message=f"Cart count was not updated to {quantity}"
    )

    # Assert
    assert cart_page.get_quantity(
        cart_item_id
    ) == quantity

    assert cart_page.get_total() == expected_total

    assert cart_page.get_cart_count() == quantity


@pytest.mark.ui
@pytest.mark.smoke
def test_remove_product_from_cart(
    filled_cart,
    cart_api
):
    # Arrange
    cart_page, item = filled_cart

    # Act
    cart_page.remove_product(
        item["cart_item_id"]
    )

    # Assert
    assert not cart_page.get_cart_items()

    response = cart_api.get_cart()

    assert response.status_code == 404

    assert response.json()["message"] == (
        "Корзина пуста"
    )


@pytest.mark.ui
@pytest.mark.regression
def test_cart_persists_after_refresh(filled_cart):
    # Arrange
    cart_page, item = filled_cart
    cart_item_id = item["cart_item_id"]

    initial_total = cart_page.get_total()

    # Act
    cart_page.driver.refresh()

    cart_page.wait_for_item(cart_item_id)

    # Assert
    assert cart_page.get_quantity(
        cart_item_id
    ) == item["quantity"]

    assert cart_page.get_product_name(
        cart_item_id
    ) == item["name"]

    assert cart_page.get_total() == initial_total


@pytest.mark.ui
@pytest.mark.regression
def test_checkout_button_is_displayed(filled_cart):
    cart_page, _ = filled_cart

    assert cart_page.is_checkout_button_displayed()