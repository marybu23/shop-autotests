from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):

    PATH = "/login"

    LOGIN_FORM = (By.ID, "login-form")
    USERNAME_INPUT = (By.ID, "login-username")
    PASSWORD_INPUT = (By.ID, "login-password")

    LOGIN_BUTTON = (
        By.CSS_SELECTOR,
        "#login-form button[type='submit']"
    )

    def open(self):
        super().open(self.PATH)

    def is_loaded(self):
        return self.find(self.LOGIN_FORM).is_displayed()

    def enter_username(self, username):
        self.fill(self.USERNAME_INPUT, username)

    def enter_password(self, password):
        self.fill(self.PASSWORD_INPUT, password)

    def click_login(self):
        self.click(self.LOGIN_BUTTON)

    def login(self, username, password):
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()