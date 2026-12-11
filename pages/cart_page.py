from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

from config import BASE_URL, TIMEOUT
from pages.base_page import BasePage


class CartPage(BasePage):
    CART_CONTAINER = (By.ID, "cart")

    CART_ITEMS = (
        By.CSS_SELECTOR, "#cart > div[id^='cart-item-']"
    )

    CART_TOTAL = (By.ID, "cart-total")
    CART_COUNT = (By.ID, "cart-count")
    CHECKOUT_BUTTON = (By.ID, "checkout-button")
    PAGE_HEADING = (By.TAG_NAME, "h1")

    def open(self):
        self.driver.get(f"{BASE_URL}/cart")

    def wait_until_loaded(self):
        WebDriverWait(self.driver, TIMEOUT).until(
            EC.url_to_be(f"{BASE_URL}/cart")
        )

        self.find(self.CART_CONTAINER)

    def get_heading(self):
        return self.find(self.PAGE_HEADING).text

    def get_cart_items(self):
        return self.driver.find_elements(*self.CART_ITEMS)

    def get_item_ids(self):
        return [
            int(
                item.get_attribute("id")
                .removeprefix("cart-item-")
            )
            for item in self.get_cart_items()
        ]

    def get_item(self, cart_item_id):
        locator = (
            By.ID, f"cart-item-{cart_item_id}"
        )

        return self.find(locator)

    def get_product_name(self, cart_item_id):
        item = self.get_item(cart_item_id)

        return item.find_element(
            By.TAG_NAME, "img"
        ).get_attribute("alt")

    def get_quantity(self, cart_item_id):
        locator = (
            By.ID, f"quantity-{cart_item_id}"
        )

        return int(
            self.find(locator).get_attribute("value")
        )

    def get_unit_price(self, cart_item_id):
        item = self.get_item(cart_item_id)

        text = item.find_element(
            By.TAG_NAME, "p"
        ).text

        price = (
            text.split("Цена за шт.:", 1)[1]
            .split("руб.", 1)[0]
            .strip()
        )

        return Decimal(price)

    def get_total(self):
        text = self.find(self.CART_TOTAL).text

        price = (
            text.removeprefix("Общая сумма:")
            .removesuffix("руб.")
            .strip()
        )

        return Decimal(price)

    def get_cart_count(self):
        text = self.find(self.CART_COUNT).text

        return int(text.strip("()").strip())

    def update_quantity(self, cart_item_id, quantity):
        locator = (
            By.ID, f"quantity-{cart_item_id}"
        )

        current_quantity = self.get_quantity(cart_item_id)

        while current_quantity != quantity:
            key = (
                Keys.ARROW_UP
                if quantity > current_quantity
                else Keys.ARROW_DOWN
            )

            expected_quantity = (
                current_quantity + 1
                if quantity > current_quantity
                else current_quantity - 1
            )

            self.find(locator).send_keys(key)

            WebDriverWait(self.driver, TIMEOUT).until(
                lambda _: self.get_quantity(cart_item_id)
                          == expected_quantity
            )

            current_quantity = expected_quantity

        self.find(locator).send_keys(Keys.TAB)

    def remove_product(self, cart_item_id):
        locator = (
            By.CSS_SELECTOR,
            f"#cart-item-{cart_item_id} button"
        )

        self.click(locator)

        WebDriverWait(self.driver, TIMEOUT).until(
            EC.invisibility_of_element_located(
                (By.ID, f"cart-item-{cart_item_id}")
            )
        )

    def wait_for_item(self, cart_item_id):
        return self.get_item(cart_item_id)

    def is_checkout_button_displayed(self):
        return self.find(
            self.CHECKOUT_BUTTON
        ).is_displayed()