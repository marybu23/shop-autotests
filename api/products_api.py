import re

import requests

from api.base_client import BaseClient


class ProductsAPI(BaseClient):

    def get_products(self) -> requests.Response:
        return self.get("/products")

    def get_product_by_id(
        self, product_id: int | str
    ) -> requests.Response:
        return self.get(f"/products/id/{product_id}")

    def create_product(
        self, product_data: dict
    ) -> requests.Response:
        return self.post(
            "/add-product",
            json=product_data
        )

    def update_product(
        self, product_id: int, product_data: dict
    ) -> requests.Response:
        return self.put(
            f"/products/id/{product_id}",
            json=product_data
        )

    def patch_product(
        self, product_id: int, product_data: dict
    ) -> requests.Response:
        return self.patch(
            f"/products/id/{product_id}",
            json=product_data
        )

    def delete_product(
        self, product_id: int
    ) -> requests.Response:
        return self.delete(f"/products/id/{product_id}")

    @staticmethod
    def extract_product_id(response_text: str) -> int:
        match = re.fullmatch(
            r"Продукт успешно добавлен с ID:\s*(\d+)",
            response_text.strip()
        )

        assert match is not None, (
            f"Product ID not found: {response_text}"
        )

        product_id = int(match.group(1))

        assert product_id > 0

        return product_id