# DemoShopping — Automated Tests

[![Automated Tests](https://github.com/marybu23/shop-autotests/actions/workflows/tests.yml/badge.svg)](https://github.com/marybu23/shop-autotests/actions/workflows/tests.yml)

Проект автоматизированного тестирования интернет-магазина DemoShopping на Python.

Включает API-, UI- и E2E-тесты, автоматическую подготовку и очистку тестовых данных, генерацию Allure-отчётов и конфигурацию CI на GitHub Actions.

**Тестовый стенд:** https://qa.demoshopping.ru

**API Documentation:** https://qa.demoshopping.ru/api-docs/

## Tech Stack

| Инструмент | Назначение |
|---|---|
| Python 3.14 | Язык программирования |
| Pytest | Тестовый фреймворк |
| Requests | API-тестирование |
| Selenium WebDriver | UI-тестирование |
| Page Object Model | Архитектура UI-тестов |
| Allure Report | Отчётность |
| PyJWT | Извлечение ID тестового пользователя |
| python-dotenv | Конфигурация окружения |
| Git / GitHub | Контроль версий |
| GitHub Actions | CI |

## Test Coverage

| Test suite | Total | Passed | Xfailed |
|---|---:|---:|---:|
| API | 48 | 46 | 2 |
| UI | 32 | 29 | 3 |
| E2E | 1 | 1 | 0 |
| **Total** | **81** | **76** | **5** |

Результаты локального регрессионного прогона от 09.08.2026.

### API Testing

- Регистрация и авторизация.
- Валидация входных данных.
- Получение списка товаров.
- Получение товара по ID.
- CRUD-операции с товарами.
- Добавление и удаление товаров из корзины.
- Изменение количества товаров.
- Проверка запросов без авторизации.
- Проверка HTTP-статусов и структуры ответов.

### UI Testing

- Регистрация и авторизация.
- Валидация форм.
- Отображение каталога.
- Фильтрация товаров.
- Сортировка по названию и цене.
- Пагинация.
- Управление корзиной.
- Пересчёт итоговой стоимости.
- Сохранение состояния после обновления страницы.

### E2E Testing

Авторизация → выбор товара → добавление в корзину → изменение количества → проверка стоимости → проверка сохранения данных → удаление товара → выход из аккаунта.

Сценарий включает проверку согласованности данных между UI и API.

## Project Structure

    shop-autotests/
    ├── .github/
    │   └── workflows/
    │       └── tests.yml
    ├── api/
    │   ├── products_api.py
    │   ├── users_api.py
    │   └── cart_api.py
    ├── data/
    │   └── product_data.py
    ├── pages/
    │   ├── base_page.py
    │   ├── login_page.py
    │   ├── catalog_page.py
    │   └── cart_page.py
    ├── tests/
    │   ├── api/
    │   ├── ui/
    │   └── e2e/
    ├── docs/
    │   └── bug-reports/
    ├── conftest.py
    ├── config.py
    ├── pytest.ini
    ├── requirements.txt
    ├── .env.example
    ├── .gitignore
    └── README.md

## Installation

Требования: Python 3.14, Google Chrome, Git.

    git clone https://github.com/marybu23/shop-autotests.git
    cd shop-autotests
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    cp .env.example .env

## Running Tests

Все тесты:

    python -m pytest

API:

    python -m pytest tests/api/

UI:

    python -m pytest tests/ui/

E2E:

    python -m pytest tests/e2e/

Smoke:

    python -m pytest -m smoke

Regression:

    python -m pytest -m regression

Headless mode:

    HEADLESS=true python -m pytest

## Allure Report

Для просмотра отчётов необходимы Java и Allure CLI.

    python -m pytest --alluredir=allure-results --clean-alluredir
    allure serve allure-results

Генерация HTML-отчёта:

    allure generate allure-results -o allure-report --clean
    allure open allure-report

Реализовано автоматическое прикрепление скриншотов и URL при падении UI-тестов, а также формирование информации о тестовом окружении.

## Test Design and Architecture

- Page Object Model.
- Разделение API-клиентов и тестовой логики.
- Pytest fixtures.
- Параметризация тестов.
- Arrange–Act–Assert.
- Explicit waits.
- Динамическая генерация тестовых данных.
- Изоляция тестовых пользователей.
- Автоматическая очистка тестовых данных.
- Конфигурация через переменные окружения.

## Known Issues

Обнаруженные дефекты документируются в [docs/bug-reports](docs/bug-reports).

| ID | Description |
|---|---|
| BUG-004 | API принимает дробный ID товара |
| BUG-005 | Ошибка 500 при полном обновлении товара |
| BUG-007 | Некорректное сообщение при ошибке авторизации |
| BUG-008 | Обратное направление сортировки по цене |
| BUG-009 | Недокументированный статус пустой корзины |

Для подтверждённых дефектов, влияющих на ожидаемые результаты тестов, используется `pytest.mark.xfail` с параметром `strict=True`.

## CI

GitHub Actions настроен для запуска тестов на Ubuntu с использованием Chrome в headless-режиме.

Workflow предусматривает:

- Установку зависимостей.
- Выполнение автоматизированных тестов.
- Сохранение результатов Allure.
- Формирование JUnit XML.
- Публикацию результатов в Artifacts.

Запуск выполняется вручную через вкладку Actions, чтобы не создавать лишнюю нагрузку на общий тестовый стенд.

## Roadmap

- Docker.
- Jenkins.
- Расширение E2E-покрытия.
- Контрактное тестирование API.

## Author

Maria Bulgakova — QA Engineer.

GitHub: [marybu23](https://github.com/marybu23)