from decimal import Decimal

import pytest

from selenium.webdriver.support.ui import WebDriverWait

from config import TIMEOUT
from pages.login_page import LoginPage
from pages.catalog_page import CatalogPage
from pages.cart_page import CartPage


@pytest.mark.e2e
@pytest.mark.smoke
def test_user_cart_flow(driver, registered_user, cart_api):
    login_page = LoginPage(driver)
    catalog_page = CatalogPage(driver)
    cart_page = CartPage(driver)

    wait = WebDriverWait(driver, TIMEOUT)

    # Login
    login_page.open()

    login_page.login(
        registered_user["username"],
        registered_user["password"]
    )

    catalog_page.wait_until_loaded()

    assert catalog_page.is_logged_in()
    assert catalog_page.get_cart_count() == 0

    # Select product
    product_id = catalog_page.get_product_ids()[0]
    product_name = catalog_page.get_product_names()[0]
    product_price = catalog_page.get_product_prices()[0]

    # Add product to cart
    catalog_page.add_product_to_cart(
        product_id,
        quantity=2
    )

    wait.until(
        lambda _: catalog_page.get_cart_count() == 2
    )

    # Open cart
    catalog_page.open_cart()
    cart_page.wait_until_loaded()

    # Verify backend state
    response = cart_api.get_cart()

    assert response.status_code == 200, response.text

    items = response.json()

    assert len(items) == 1

    item = items[0]
    cart_item_id = item["cart_item_id"]

    assert item["product_id"] == product_id
    assert item["quantity"] == 2

    # Verify cart UI
    cart_page.wait_for_item(cart_item_id)

    assert cart_page.get_product_name(
        cart_item_id
    ) == product_name

    assert cart_page.get_quantity(
        cart_item_id
    ) == 2

    assert cart_page.get_unit_price(
        cart_item_id
    ) == product_price

    assert cart_page.get_total() == product_price * 2

    # Update quantity
    cart_page.update_quantity(
        cart_item_id,
        quantity=3
    )

    expected_total = product_price * 3

    wait.until(
        lambda _: cart_page.get_total() == expected_total
    )

    wait.until(
        lambda _: cart_page.get_cart_count() == 3
    )

    assert cart_page.get_quantity(
        cart_item_id
    ) == 3

    # Verify persistence
    driver.refresh()

    cart_page.wait_for_item(cart_item_id)

    assert cart_page.get_quantity(
        cart_item_id
    ) == 3

    assert cart_page.get_total() == expected_total

    # Verify backend after refresh
    response = cart_api.get_cart()

    assert response.status_code == 200

    items = response.json()

    assert len(items) == 1
    assert items[0]["cart_item_id"] == cart_item_id
    assert items[0]["quantity"] == 3

    assert Decimal(
        items[0]["price"]
    ) == product_price

    # Remove product
    cart_page.remove_product(cart_item_id)

    assert not cart_page.get_cart_items()

    wait.until(
        lambda _: cart_page.get_cart_count() == 0
    )

    response = cart_api.get_cart()

    assert response.status_code == 404

    assert response.json()["message"] == (
        "Корзина пуста"
    )

    # Logout
    catalog_page.open()
    catalog_page.logout()
    catalog_page.wait_until_logged_out()

    assert not driver.execute_script(
        "return localStorage.getItem('authToken');"
    )