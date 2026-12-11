import jwt
import requests

from api.base_client import BaseClient


class UsersAPI(BaseClient):

    def register(
        self,
        username: str,
        password: str
    ) -> requests.Response:
        return self.post(
            "/register",
            json={
                "username": username,
                "password": password
            }
        )

    def login(
        self,
        username: str,
        password: str
    ) -> requests.Response:
        return self.post(
            "/login",
            json={
                "username": username,
                "password": password
            }
        )

    def delete_user(
        self,
        user_id: int
    ) -> requests.Response:
        return self.delete(f"/users/{user_id}")

    @staticmethod
    def get_user_id(token: str) -> int:
        payload = jwt.decode(
            token,
            options={"verify_signature": False}
        )

        user_id = payload["id"]

        assert type(user_id) is int
        assert user_id > 0

        return user_id