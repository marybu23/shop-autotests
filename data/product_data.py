from uuid import uuid4


def generate_product() -> dict:
    return {
        "name": f"QA Product {uuid4().hex[:12]}",
        "description": "Product created by automated tests",
        "price": 100,
        "category": "Electronics",
        "manufacturer": "QA Manufacturer",
        "imageUrl": "http://example.com/image.jpg",
        "freeShipping": True
    }