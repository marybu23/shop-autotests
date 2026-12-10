import pytest


@pytest.mark.api
@pytest.mark.smoke
def test_login_success(users_api, registered_user):
    # Act
    response = users_api.login(
        registered_user["username"],
        registered_user["password"]
    )

    # Assert
    assert response.status_code == 200

    body = response.json()

    assert body["message"] == "Вход выполнен успешно"
    assert isinstance(body["token"], str)
    assert body["token"]


@pytest.mark.api
@pytest.mark.regression
def test_login_with_wrong_password(users_api, registered_user):
    # Act
    response = users_api.login(
        registered_user["username"],
        "Wrong1234"
    )

    # Assert
    assert response.status_code == 400


@pytest.mark.api
@pytest.mark.regression
def test_login_nonexistent_user(users_api, user_data):
    # Act
    response = users_api.login(
        user_data["username"],
        user_data["password"]
    )

    # Assert
    assert response.status_code == 400
    assert response.text == "Неверный логин или пароль"


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "username, password",
    [
        pytest.param("", "Test1234", id="empty_username"),
        pytest.param("qa_user", "", id="empty_password"),
        pytest.param("", "", id="empty_credentials")
    ]
)
def test_login_with_empty_fields(users_api, username, password):
    # Act
    response = users_api.login(username, password)

    # Assert
    assert response.status_code == 400