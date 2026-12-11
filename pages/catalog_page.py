from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

from config import BASE_URL, TIMEOUT
from pages.base_page import BasePage


class CatalogPage(BasePage):
    LOGIN_BUTTON = (By.ID, "login-button")
    LOGOUT_BUTTON = (By.ID, "logout-button")

    PRODUCT_CARDS = (
        By.CSS_SELECTOR, "#product-list > div"
    )

    CATEGORY_SELECT = (By.ID, "category")
    MANUFACTURER_SELECT = (By.ID, "manufacturer")
    SORT_SELECT = (By.ID, "sort-order")

    FREE_SHIPPING_CHECKBOX = (By.ID, "free-shipping")

    APPLY_FILTERS_BUTTON = (By.ID, "apply-filters")
    RESET_FILTERS_BUTTON = (By.ID, "reset-filters")

    PAGINATION_BUTTONS = (
        By.CSS_SELECTOR, "#pagination button"
    )

    ACTIVE_PAGE = (
        By.CSS_SELECTOR, "#pagination button.active"
    )

    PRODUCT_NAME = (By.TAG_NAME, "h2")

    ADD_TO_CART_BUTTON = (
        By.CSS_SELECTOR, ".add-to-cart-button"
    )

    CART_LINK = (By.CSS_SELECTOR, "a[href='/cart']")
    CART_COUNT = (By.ID, "cart-count")

    def open(self):
        self.driver.get(f"{BASE_URL}/")

    def wait_until_loaded(self):
        WebDriverWait(self.driver, TIMEOUT).until(
            EC.url_to_be(f"{BASE_URL}/")
        )

    def is_logged_in(self):
        return WebDriverWait(self.driver, TIMEOUT).until(
            EC.visibility_of_element_located(
                self.LOGOUT_BUTTON
            )
        ).is_displayed()

    def logout(self):
        WebDriverWait(self.driver, TIMEOUT).until(
            EC.element_to_be_clickable(
                self.LOGOUT_BUTTON
            )
        ).click()

    def wait_until_logged_out(self):
        WebDriverWait(self.driver, TIMEOUT).until(
            EC.visibility_of_element_located(
                self.LOGIN_BUTTON
            )
        )

        WebDriverWait(self.driver, TIMEOUT).until(
            EC.invisibility_of_element_located(
                self.LOGOUT_BUTTON
            )
        )

    def get_product_cards(self):
        return WebDriverWait(self.driver, TIMEOUT).until(
            EC.visibility_of_all_elements_located(
                self.PRODUCT_CARDS
            )
        )

    def get_product_names(self):
        return [
            card.find_element(*self.PRODUCT_NAME).text
            for card in self.get_product_cards()
        ]

    def get_product_ids(self):
        return [
            int(
                card.find_element(
                    *self.ADD_TO_CART_BUTTON
                ).get_attribute("data-product-id")
            )
            for card in self.get_product_cards()
        ]

    def get_product_attribute(self, card, prefix):
        paragraphs = card.find_elements(By.TAG_NAME, "p")

        for paragraph in paragraphs:
            text = paragraph.text

            if text.startswith(prefix):
                return text.removeprefix(prefix).strip()

        raise ValueError(
            f"Product attribute not found: {prefix}"
        )

    def get_product_prices(self):
        return [
            Decimal(
                self.get_product_attribute(
                    card, "Цена:"
                ).removesuffix("USD").strip()
            )
            for card in self.get_product_cards()
        ]

    def get_product_categories(self):
        return [
            self.get_product_attribute(card, "Категория:")
            for card in self.get_product_cards()
        ]

    def get_product_manufacturers(self):
        return [
            self.get_product_attribute(
                card, "Производитель:"
            )
            for card in self.get_product_cards()
        ]

    def get_product_shipping(self):
        return [
            self.get_product_attribute(
                card, "Бесплатная доставка:"
            )
            for card in self.get_product_cards()
        ]

    def select_category(self, category):
        Select(
            self.find(self.CATEGORY_SELECT)
        ).select_by_value(category)

    def select_manufacturer(self, manufacturer):
        Select(
            self.find(self.MANUFACTURER_SELECT)
        ).select_by_value(manufacturer)

    def set_free_shipping(self, enabled=True):
        checkbox = self.find(
            self.FREE_SHIPPING_CHECKBOX
        )

        if checkbox.is_selected() != enabled:
            checkbox.click()

    def wait_for_catalog_update(self, previous_card):
        WebDriverWait(self.driver, TIMEOUT).until(
            EC.staleness_of(previous_card)
        )

        self.get_product_cards()

    def apply_filters(self):
        previous_card = self.get_product_cards()[0]

        self.click(self.APPLY_FILTERS_BUTTON)

        self.wait_for_catalog_update(previous_card)

    def reset_filters(self):
        previous_card = self.get_product_cards()[0]

        self.click(self.RESET_FILTERS_BUTTON)

        self.wait_for_catalog_update(previous_card)

    def sort_by(self, value):
        select = Select(self.find(self.SORT_SELECT))

        current_value = (
            select.first_selected_option.get_attribute("value")
        )

        if current_value == value:
            return

        previous_card = self.get_product_cards()[0]

        select.select_by_value(value)

        self.wait_for_catalog_update(previous_card)

    def get_selected_category(self):
        return Select(
            self.find(self.CATEGORY_SELECT)
        ).first_selected_option.get_attribute("value")

    def get_selected_manufacturer(self):
        return Select(
            self.find(self.MANUFACTURER_SELECT)
        ).first_selected_option.get_attribute("value")

    def is_free_shipping_selected(self):
        return self.find(
            self.FREE_SHIPPING_CHECKBOX
        ).is_selected()

    def get_active_page(self):
        return int(
            self.find(self.ACTIVE_PAGE).text
        )

    def get_page_numbers(self):
        buttons = self.driver.find_elements(
            *self.PAGINATION_BUTTONS
        )

        return [
            int(button.text)
            for button in buttons
            if button.text.isdigit()
        ]

    def go_to_page(self, page_number):
        locator = (
            By.XPATH,
            f"//div[@id='pagination']/button"
            f"[normalize-space()='{page_number}']"
        )

        self.click(locator)

        WebDriverWait(self.driver, TIMEOUT).until(
            lambda _: self.get_active_page() == page_number
        )

    def add_product_to_cart(self, product_id, quantity=1):
        quantity_locator = (
            By.ID, f"quantity-{product_id}"
        )

        button_locator = (
            By.CSS_SELECTOR,
            f".add-to-cart-button[data-product-id='{product_id}']"
        )

        quantity_input = self.find(quantity_locator)
        quantity_input.clear()
        quantity_input.send_keys(str(quantity))

        self.click(button_locator)

    def get_cart_count(self):
        text = self.find(self.CART_COUNT).text

        return int(text.strip("()").strip())

    def open_cart(self):
        self.click(self.CART_LINK)

        WebDriverWait(self.driver, TIMEOUT).until(
            EC.url_to_be(f"{BASE_URL}/cart")
        )