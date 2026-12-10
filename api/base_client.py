import requests

from config import BASE_URL, TIMEOUT


class BaseClient:

    def __init__(
        self,
        base_url: str = BASE_URL,
        timeout: int = TIMEOUT
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return self.session.get(
            f"{self.base_url}{endpoint}",
            timeout=self.timeout,
            **kwargs
        )

    def close(self):
        self.session.close()