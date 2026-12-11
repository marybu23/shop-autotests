from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import BASE_URL, TIMEOUT
from pages.base_page import BasePage


class CatalogPage(BasePage):
    LOGIN_BUTTON = (By.ID, "login-button")
    LOGOUT_BUTTON = (By.ID, "logout-button")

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