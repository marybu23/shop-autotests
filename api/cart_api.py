import requests

from config import BASE_URL, TIMEOUT


class CartAPI:
    def __init__(self, token=None):
        self.session = requests.Session()

        if token:
            self.session.headers.update({
                "Authorization": f"Bearer {token}"
            })

    def get_cart(self):
        return self.session.get(
            f"{BASE_URL}/getCart",
            timeout=TIMEOUT
        )

    def add_product(self, product_id, quantity=1):
        return self.session.post(
            f"{BASE_URL}/cart",
            json={
                "productId": product_id,
                "quantity": quantity
            },
            timeout=TIMEOUT
        )

    def update_quantity(self, cart_item_id, quantity):
        return self.session.patch(
            f"{BASE_URL}/cart/{cart_item_id}",
            json={
                "quantity": quantity
            },
            timeout=TIMEOUT
        )

    def delete_product(self, cart_item_id):
        return self.session.delete(
            f"{BASE_URL}/cart/{cart_item_id}",
            timeout=TIMEOUT
        )

    def close(self):
        self.session.close()