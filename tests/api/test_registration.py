import pytest


@pytest.mark.api
@pytest.mark.smoke
@pytest.mark.parametrize(
    "password",
    [
        pytest.param("Test1234", id="min_length"),
        pytest.param("Test12345", id="above_min_length")
    ]
)
def test_register_success(register_user, user_data, password):
    # Arrange
    username = user_data["username"]

    # Act
    response = register_user(username, password)

    # Assert
    assert response.status_code == 200

    body = response.json()

    assert body["message"] == "Регистрация выполнена успешно"


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "password",
    [
        pytest.param("Test123", id="below_min_length"),
        pytest.param("12345678", id="digits_only"),
        pytest.param("abcdefgh", id="letters_only"),
        pytest.param("", id="empty_password")
    ]
)
def test_register_invalid_password(
    register_user, user_data, password
):
    # Arrange
    username = user_data["username"]

    # Act
    response = register_user(username, password)

    # Assert
    assert response.status_code == 400


@pytest.mark.api
@pytest.mark.regression
def test_register_empty_username(register_user):
    # Act
    response = register_user("", "Test1234")

    # Assert
    assert response.status_code == 400


@pytest.mark.api
@pytest.mark.regression
def test_register_duplicate_user(register_user, user_data):
    # Arrange
    username = user_data["username"]
    password = user_data["password"]

    response = register_user(username, password)

    assert response.status_code == 200

    # Act
    response = register_user(username, password)

    # Assert
    assert response.status_code == 400