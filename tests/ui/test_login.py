import pytest

from pages.login_page import LoginPage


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