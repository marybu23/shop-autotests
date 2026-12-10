import pytest


@pytest.mark.api
@pytest.mark.smoke
def test_get_products_status_code(products_response):
    assert products_response.status_code == 200


@pytest.mark.api
def test_get_products_content_type(products_response):
    assert "application/json" in products_response.headers.get(
        "Content-Type", ""
    )


@pytest.mark.api
def test_get_products_response_type(products_response):
    assert products_response.status_code == 200
    assert isinstance(products_response.json(), list)


@pytest.mark.api
@pytest.mark.regression
def test_get_products_not_empty(products):
    assert isinstance(products, list)
    assert len(products) > 0, "Product list is empty"


@pytest.mark.api
@pytest.mark.regression
def test_products_are_objects(products):
    assert isinstance(products, list)
    assert products

    for product in products:
        assert isinstance(product, dict), (
            f"Expected product object, got {type(product)}"
        )


@pytest.mark.api
@pytest.mark.regression
def test_product_ids_are_unique(products):
    assert isinstance(products, list)
    assert products

    product_ids = []

    for product in products:
        product_ids.append(product["product_id"])

    assert len(product_ids) == len(set(product_ids)), (
        "Duplicate product IDs found"
    )


@pytest.mark.api
@pytest.mark.regression
def test_product_required_fields(products):
    required_fields = {
        "product_id",
        "name",
        "description",
        "price",
        "category",
        "manufacturer",
        "imageUrl",
        "freeShipping"
    }

    assert isinstance(products, list)
    assert products

    for product in products:
        missing_fields = required_fields - product.keys()

        assert not missing_fields, (
            f"Missing fields: {missing_fields}"
        )


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "field, expected_type",
    [
        ("product_id", int),
        ("name", str),
        ("description", str),
        ("category", str),
        ("manufacturer", str),
        ("imageUrl", str),
    ]
)
def test_product_field_type(products, field, expected_type):
    assert isinstance(products, list)
    assert products

    for product in products:
        assert field in product, f"Missing field: {field}"

        assert type(product[field]) is expected_type, (
            f"Product {product.get('product_id')}: "
            f"field '{field}' has incorrect type"
        )