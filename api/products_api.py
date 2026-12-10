import requests

from api.base_client import BaseClient


class ProductsAPI(BaseClient):

    def get_products(self) -> requests.Response:
        return self.get("/products")

    def get_product_by_id(
        self,
        product_id: int | str
    ) -> requests.Response:
        return self.get(f"/products/id/{product_id}")