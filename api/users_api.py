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