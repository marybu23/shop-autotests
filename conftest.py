from uuid import uuid4

import pytest

from api.products_api import ProductsAPI
from api.users_api import UsersAPI


@pytest.fixture
def products_api():
    client = ProductsAPI()
    yield client
    client.close()


@pytest.fixture
def products_response(products_api):
    return products_api.get_products()


@pytest.fixture
def products(products_response):
    assert products_response.status_code == 200
    return products_response.json()


@pytest.fixture
def users_api():
    client = UsersAPI()
    yield client
    client.close()


@pytest.fixture
def user_data():
    return {
        "username": f"qa_{uuid4().hex[:12]}",
        "password": "Test1234"
    }


@pytest.fixture
def registered_user(users_api, user_data):
    response = users_api.register(
        user_data["username"],
        user_data["password"]
    )

    assert response.status_code == 200

    response = users_api.login(
        user_data["username"],
        user_data["password"]
    )

    assert response.status_code == 200

    token = response.json()["token"]

    user_id = users_api.get_user_id(token)

    yield {
        **user_data,
        "user_id": user_id,
        "token": token
    }

    response = users_api.delete_user(user_id)

    assert response.status_code == 200, (
        f"Failed to delete test user {user_id}"
    )


@pytest.fixture
def register_user(users_api):
    created_users = []

    def register(username: str, password: str):
        response = users_api.register(username, password)

        if response.status_code == 200:
            created_users.append((username, password))

        return response

    yield register

    cleanup_errors = []

    for username, password in created_users:
        try:
            response = users_api.login(username, password)

            assert response.status_code == 200

            token = response.json()["token"]
            user_id = users_api.get_user_id(token)

            response = users_api.delete_user(user_id)

            assert response.status_code == 200

        except Exception as error:
            cleanup_errors.append(
                f"{username}: {type(error).__name__}"
            )

    assert not cleanup_errors, (
        f"Failed to clean up test users: {cleanup_errors}"
    )