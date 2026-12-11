import platform

from uuid import uuid4
from pathlib import Path
from importlib.metadata import version
import os

import pytest
import allure

from selenium import webdriver

from config import BASE_URL
from data.product_data import generate_product
from api.products_api import ProductsAPI
from api.users_api import UsersAPI
from api.cart_api import CartAPI


# Product API fixtures

@pytest.fixture
def products_api():
    client = ProductsAPI()

    try:
        yield client
    finally:
        client.close()


@pytest.fixture
def products_response(products_api):
    return products_api.get_products()


@pytest.fixture
def products(products_response):
    assert products_response.status_code == 200

    return products_response.json()


@pytest.fixture
def product_data():
    return generate_product()


@pytest.fixture
def created_product(products_api, product_data):
    response = products_api.create_product(product_data)

    assert response.status_code == 200

    product_id = products_api.extract_product_id(
        response.text
    )

    try:
        yield {
            "product_id": product_id,
            "data": product_data
        }

    finally:
        response = products_api.get_product_by_id(
            product_id
        )

        if response.status_code == 200:
            assert response.json()["name"] == product_data["name"], (
                "Product identity mismatch"
            )

            response = products_api.delete_product(
                product_id
            )

            assert response.status_code == 200

            response = products_api.get_product_by_id(
                product_id
            )

            assert response.status_code == 404

        else:
            assert response.status_code == 404


# User API fixtures

@pytest.fixture
def users_api():
    client = UsersAPI()

    try:
        yield client
    finally:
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

    try:
        yield {
            **user_data,
            "user_id": user_id,
            "token": token
        }

    finally:
        response = users_api.delete_user(user_id)

        assert response.status_code == 200, (
            f"Failed to delete test user {user_id}"
        )


@pytest.fixture
def register_user(users_api):
    created_users = []

    def register(username: str, password: str):
        response = users_api.register(
            username,
            password
        )

        if response.status_code == 200:
            created_users.append(
                (username, password)
            )

        return response

    try:
        yield register

    finally:
        cleanup_errors = []

        for username, password in created_users:
            try:
                response = users_api.login(
                    username,
                    password
                )

                assert response.status_code == 200

                token = response.json()["token"]

                user_id = users_api.get_user_id(
                    token
                )

                response = users_api.delete_user(
                    user_id
                )

                assert response.status_code == 200

            except Exception as error:
                cleanup_errors.append(
                    f"{username}: {type(error).__name__}"
                )

        assert not cleanup_errors, (
            f"Failed to clean up test users: {cleanup_errors}"
        )


# Cart API fixtures

@pytest.fixture
def cart_api(registered_user):
    api = CartAPI(registered_user["token"])

    try:
        yield api

    finally:
        try:
            response = api.get_cart()

            if response.status_code == 200:
                for item in response.json():
                    delete_response = api.delete_product(
                        item["cart_item_id"]
                    )

                    assert delete_response.status_code == 200, (
                        "Failed to clean up cart: "
                        f"{delete_response.text}"
                    )

            else:
                assert response.status_code == 404, (
                    f"Failed to get cart: {response.text}"
                )

                assert response.json().get("message") == (
                    "Корзина пуста"
                )

        finally:
            api.close()


@pytest.fixture
def unauthorized_cart_api():
    api = CartAPI()

    try:
        yield api

    finally:
        api.close()


# WebDriver fixture

@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()

    options.add_argument("--window-size=1440,1000")

    if os.getenv("HEADLESS", "false").lower() == "true":
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

    browser = webdriver.Chrome(options=options)

    try:
        yield browser

    finally:
        browser.quit()


# Allure failure attachments

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        driver = item.funcargs.get("driver")

        if driver is not None:
            try:
                allure.attach(
                    driver.get_screenshot_as_png(),
                    name="Failure screenshot",
                    attachment_type=allure.attachment_type.PNG
                )

                allure.attach(
                    driver.current_url,
                    name="Current URL",
                    attachment_type=allure.attachment_type.TEXT
                )

            except Exception as error:
                allure.attach(
                    str(error),
                    name="Attachment error",
                    attachment_type=allure.attachment_type.TEXT
                )


# Allure environment information

def pytest_sessionfinish(session, exitstatus):
    results_dir = session.config.getoption(
        "--alluredir",
        default=None
    )

    if not results_dir:
        return

    environment = {
        "Project": "DemoShopping",
        "Base.URL": BASE_URL,
        "OS": platform.system(),
        "OS.Version": platform.release(),
        "Architecture": platform.machine(),
        "Python": platform.python_version(),
        "Pytest": pytest.__version__,
        "Selenium": version("selenium"),
        "Requests": version("requests"),
        "Allure.Pytest": version("allure-pytest")
    }

    results_path = Path(results_dir)

    results_path.mkdir(
        parents=True,
        exist_ok=True
    )

    content = "\n".join(
        f"{key}={value}"
        for key, value in environment.items()
    )

    (results_path / "environment.properties").write_text(
        content,
        encoding="utf-8"
    )