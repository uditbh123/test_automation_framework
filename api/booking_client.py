import requests


class BookingClient:
    """
    Client for the Restful Booker API: the API version of a page object.
    Tests say what they want; this class knows the paths and headers.
    """

    def __init__(self, base_url: str, timeout: int = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers["Accept"] = "application/json"

    def _send(self, method: str, path: str, **kwargs) -> requests.Response:
        return self.session.request(
            method, f"{self.base_url}{path}", timeout=self.timeout, **kwargs
        )

    def request_token(self, username: str, password: str) -> requests.Response:
        return self._send("POST", "/auth", json={"username": username, "password": password})

    def create(self, booking: dict) -> requests.Response:
        return self._send("POST", "/booking", json=booking)

    def get(self, booking_id: int) -> requests.Response:
        return self._send("GET", f"/booking/{booking_id}")

    def find(self, **filters) -> requests.Response:
        return self._send("GET", "/booking", params=filters)

    def update(self, booking_id: int, booking: dict, token: str = None) -> requests.Response:
        return self._send("PUT", f"/booking/{booking_id}", json=booking, headers=self._auth(token))

    def delete(self, booking_id: int, token: str = None) -> requests.Response:
        return self._send("DELETE", f"/booking/{booking_id}", headers=self._auth(token))

    @staticmethod
    def _auth(token: str) -> dict:
        return {"Cookie": f"token={token}"} if token else {}
