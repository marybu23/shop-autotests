import pytest

from pages.catalog_page import CatalogPage
from uuid import uuid4
from pages.login_page import LoginPage

class KnownLoginMessageBug(AssertionError):
    pass

@pytest.mark.ui
@pytest.mark.smoke
def test_login_page_is_loaded(driver):
    # Arrange
    login_page = LoginPage(driver)

    # Act
    login_page.open()

    # Assert
    assert login_page.is_loaded()
    assert driver.title == "Вход и регистрация"


@pytest.mark.ui
@pytest.mark.regression
def test_login_form_elements_are_displayed(driver):
    # Arrange
    login_page = LoginPage(driver)

    # Act
    login_page.open()

    # Assert
    assert login_page.find(
        login_page.USERNAME_INPUT
    ).is_displayed()

    assert login_page.find(
        login_page.PASSWORD_INPUT
    ).is_displayed()

    assert login_page.find(
        login_page.LOGIN_BUTTON
    ).is_enabled()


@pytest.mark.ui
@pytest.mark.regression
@pytest.mark.parametrize(
    "username, password, invalid_field",
    [
        pytest.param(
            "",
            "Test1234",
            "USERNAME_INPUT",
            id="empty_username"
        ),
        pytest.param(
            "qa_test",
            "",
            "PASSWORD_INPUT",
            id="empty_password"
        ),
        pytest.param(
            "",
            "",
            "USERNAME_INPUT",
            id="empty_credentials"
        )
    ]
)
def test_login_required_fields(
    driver, username, password, invalid_field
):
    # Arrange
    login_page = LoginPage(driver)
    login_page.open()

    # Act
    login_page.login(username, password)

    # Assert
    locator = getattr(login_page, invalid_field)
    element = login_page.find(locator)

    validity = element.get_property("validity")

    assert validity["valueMissing"] is True
    assert validity["valid"] is False
    assert element.get_property("validationMessage")


@pytest.mark.ui
@pytest.mark.regression
@pytest.mark.xfail(
    reason="BUG-007: incorrect login error message",
    strict=True,
    raises=KnownLoginMessageBug
)
def test_login_nonexistent_user(driver):
    # Arrange
    login_page = LoginPage(driver)
    login_page.open()

    username = f"qa_{uuid4().hex[:12]}"
    password = "Test1234"

    # Act
    login_page.login(username, password)
    message = login_page.get_toast_message()

    # Assert
    assert login_page.is_loaded()

    if message == "Произошла ошибка при обработке запроса":
        raise KnownLoginMessageBug(message)

    assert message == "Неверный логин или пароль"


@pytest.mark.ui
@pytest.mark.smoke
def test_login_success(driver, registered_user):
    # Arrange
    login_page = LoginPage(driver)
    catalog_page = CatalogPage(driver)

    login_page.open()

    # Act
    login_page.login(
        registered_user["username"],
        registered_user["password"]
    )

    # Assert
    catalog_page.wait_until_loaded()

    assert catalog_page.is_logged_in()
    assert driver.title == "Интернет-магазин"


@pytest.mark.ui
@pytest.mark.regression
def test_auth_token_is_saved(driver, registered_user):
    # Arrange
    login_page = LoginPage(driver)
    catalog_page = CatalogPage(driver)

    login_page.open()

    # Act
    login_page.login(
        registered_user["username"],
        registered_user["password"]
    )

    # Assert
    catalog_page.wait_until_loaded()
    assert catalog_page.is_logged_in()

    token = driver.execute_script(
        "return localStorage.getItem('authToken')"
    )

    assert isinstance(token, str)
    assert token.strip(), "Auth token is empty"


@pytest.mark.ui
@pytest.mark.regression
def test_logout_success(driver, registered_user):
    # Arrange
    login_page = LoginPage(driver)
    catalog_page = CatalogPage(driver)

    login_page.open()

    login_page.login(
        registered_user["username"],
        registered_user["password"]
    )

    catalog_page.wait_until_loaded()
    assert catalog_page.is_logged_in()

    # Act
    catalog_page.logout()

    # Assert
    catalog_page.wait_until_logged_out()

    token = driver.execute_script(
        "return localStorage.getItem('authToken')"
    )

    assert token is None, (
        "Auth token was not removed after logout"
    )