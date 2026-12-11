import pytest

from selenium.webdriver.support.ui import WebDriverWait

from config import TIMEOUT
from pages.catalog_page import CatalogPage


@pytest.fixture
def catalog_page(driver):
    page = CatalogPage(driver)
    page.open()
    page.get_product_cards()

    return page


@pytest.mark.ui
@pytest.mark.smoke
def test_catalog_products_are_displayed(catalog_page):
    # Act
    cards = catalog_page.get_product_cards()
    names = catalog_page.get_product_names()
    product_ids = catalog_page.get_product_ids()

    # Assert
    assert cards, "Product cards are missing"
    assert all(names), "Empty product name found"
    assert len(cards) == len(product_ids)
    assert len(product_ids) == len(set(product_ids)), (
        "Duplicate product IDs found"
    )


@pytest.mark.ui
@pytest.mark.regression
def test_filter_by_category(catalog_page):
    # Arrange
    category = "Phones"

    # Act
    catalog_page.select_category(category)
    catalog_page.apply_filters()

    # Assert
    categories = catalog_page.get_product_categories()

    assert categories, "No products found"

    assert all(value == category for value in categories), (
        f"Expected category: {category}\n"
        f"Actual categories: {categories}"
    )


@pytest.mark.ui
@pytest.mark.regression
def test_filter_by_manufacturer(catalog_page):
    # Arrange
    manufacturer = "Samsung"

    # Act
    catalog_page.select_manufacturer(manufacturer)
    catalog_page.apply_filters()

    # Assert
    manufacturers = catalog_page.get_product_manufacturers()

    assert manufacturers, "No products found"

    assert all(
        value == manufacturer for value in manufacturers
    ), (
        f"Expected manufacturer: {manufacturer}\n"
        f"Actual manufacturers: {manufacturers}"
    )


@pytest.mark.ui
@pytest.mark.regression
def test_filter_by_free_shipping(catalog_page):
    # Act
    catalog_page.set_free_shipping(True)
    catalog_page.apply_filters()

    # Assert
    shipping = catalog_page.get_product_shipping()

    assert shipping, "No products found"

    assert all(value == "Да" for value in shipping), (
        f"Unexpected shipping values: {shipping}"
    )


@pytest.mark.ui
@pytest.mark.regression
@pytest.mark.xfail(
    reason="BUG-008: price sorting direction is reversed",
    strict=True,
    raises=AssertionError
)
@pytest.mark.parametrize(
    "sort_order, reverse",
    [
        pytest.param("price-asc", False, id="ascending"),
        pytest.param("price-desc", True, id="descending")
    ]
)
def test_sort_by_price(catalog_page, sort_order, reverse):
    # Act
    catalog_page.sort_by(sort_order)

    # Assert
    prices = catalog_page.get_product_prices()
    expected = sorted(prices, reverse=reverse)

    assert len(prices) >= 2, (
        "Not enough products to verify sorting"
    )

    assert prices == expected, (
        f"Sort order: {sort_order}\n"
        f"Actual: {prices}\n"
        f"Expected: {expected}"
    )


@pytest.mark.ui
@pytest.mark.regression
@pytest.mark.parametrize(
    "sort_order, reverse",
    [
        pytest.param("name-asc", False, id="ascending"),
        pytest.param("name-desc", True, id="descending")
    ]
)
def test_sort_by_name(catalog_page, sort_order, reverse):
    # Act
    catalog_page.sort_by(sort_order)

    # Assert
    names = catalog_page.get_product_names()

    expected = sorted(
        names, key=str.casefold, reverse=reverse
    )

    assert len(names) >= 2, (
        "Not enough products to verify sorting"
    )

    assert names == expected, (
        f"Sort order: {sort_order}\n"
        f"Actual: {names}\n"
        f"Expected: {expected}"
    )


@pytest.mark.ui
@pytest.mark.regression
def test_reset_filters(catalog_page):
    # Arrange
    initial_ids = catalog_page.get_product_ids()

    catalog_page.select_category("Phones")
    catalog_page.set_free_shipping(True)
    catalog_page.apply_filters()

    filtered_ids = catalog_page.get_product_ids()
    categories = catalog_page.get_product_categories()
    shipping = catalog_page.get_product_shipping()

    assert filtered_ids != initial_ids, (
        "Product list did not change after applying filters"
    )

    assert categories
    assert shipping

    assert all(value == "Phones" for value in categories)
    assert all(value == "Да" for value in shipping)

    # Act
    catalog_page.reset_filters()

    # Assert
    assert catalog_page.get_selected_category() == ""
    assert catalog_page.get_selected_manufacturer() == ""
    assert not catalog_page.is_free_shipping_selected()

    actual_ids = catalog_page.get_product_ids()

    assert actual_ids == initial_ids, (
        f"Expected product IDs: {initial_ids}\n"
        f"Actual product IDs: {actual_ids}"
    )


@pytest.mark.ui
@pytest.mark.regression
def test_catalog_pagination(catalog_page):
    # Arrange
    first_page_ids = catalog_page.get_product_ids()

    assert 2 in catalog_page.get_page_numbers(), (
        "Second catalog page is missing"
    )

    # Act
    catalog_page.go_to_page(2)

    WebDriverWait(catalog_page.driver, TIMEOUT).until(
        lambda _: catalog_page.get_product_ids() != first_page_ids
    )

    # Assert
    second_page_ids = catalog_page.get_product_ids()

    assert catalog_page.get_active_page() == 2
    assert second_page_ids, "Second page is empty"

    assert not set(first_page_ids).intersection(second_page_ids), (
        "Duplicate products found across catalog pages"
    )