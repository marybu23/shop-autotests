import jwt

from selenium.webdriver.support.ui import WebDriverWait

from api.users_api import UsersAPI
from config import TIMEOUT
from uuid import uuid4

import pytest

from pages.login_page import LoginPage


@pytest.mark.ui
@pytest.mark.smoke
def test_registration_form_is_displayed(driver):
    # Arrange
    login_page = LoginPage(driver)

    # Act
    login_page.open()

    # Assert
    assert login_page.is_registration_form_displayed()


@pytest.mark.ui
@pytest.mark.regression
@pytest.mark.parametrize(
    "username, password, invalid_locator",
    [
        pytest.param(
            "",
            "Test1234",
            LoginPage.REGISTER_USERNAME_INPUT,
            id="empty_username"
        ),
        pytest.param(
            "qa_test",
            "",
            LoginPage.REGISTER_PASSWORD_INPUT,
            id="empty_password"
        ),
        pytest.param(
            "",
            "",
            LoginPage.REGISTER_USERNAME_INPUT,
            id="empty_credentials"
        )
    ]
)
def test_registration_required_fields(
    driver, username, password, invalid_locator
):
    # Arrange
    login_page = LoginPage(driver)
    login_page.open()

    # Act
    login_page.register(username, password)

    # Assert
    element = login_page.find(invalid_locator)
    validity = element.get_property("validity")

    assert validity["valueMissing"] is True
    assert validity["valid"] is False
    assert element.get_property("validationMessage")


@pytest.mark.ui
@pytest.mark.smoke
def test_registration_success(driver):
    # Arrange
    login_page = LoginPage(driver)
    users_api = UsersAPI()

    username = f"qa_{uuid4().hex[:12]}"
    password = "Test1234"
    user_id = None

    try:
        login_page.open()

        # Act
        login_page.register(username, password)

        # Assert
        def login_is_successful(_):
            response = users_api.login(username, password)

            if response.status_code == 400:
                return False

            assert response.status_code == 200, response.status_code

            return response

        response = WebDriverWait(
            driver,
            TIMEOUT,
            poll_frequency=1
        ).until(login_is_successful)

        token = response.json()["token"]

        payload = jwt.decode(
            token,
            options={"verify_signature": False}
        )

        user_id = payload["id"]

        assert isinstance(user_id, int)
        assert isinstance(token, str)
        assert token.strip()

    finally:
        try:
            if user_id is not None:
                response = users_api.delete_user(user_id)
                assert response.status_code == 200
        finally:
            users_api.close()