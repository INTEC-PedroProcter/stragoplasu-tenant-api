import time, httpx
from infrastructure.identity.token_provider import TokenProvider


class KeycloakTokenProvider(TokenProvider):

    def __init__(
        self,
        http_client: httpx.Client,
        server_url: str,
        realm: str,
        client_id: str,
        client_secret: str,
    ):
        self.http_client = http_client
        self.token_url = (
            f"{server_url.rstrip('/')}/realms/{realm}" "/protocol/openid-connect/token"
        )

        self.client_id = client_id
        self.client_secret = client_secret

        self._access_token: str | None = None
        self._expires_at: float = 300

    def get_access_token(self) -> str:
        # Return cached token if still valid
        if self._access_token is not None and time.monotonic() < self._expires_at:
            return self._access_token

        response = self.http_client.post(
            self.token_url,
            data={
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
            },
        )

        response.raise_for_status()

        token_data = response.json()

        access_token = token_data["access_token"]
        expires_in = int(token_data["expires_in"])

        # Refresh before expiration (30-second safety margin)
        cache_seconds = max(0, expires_in - 30)

        self._access_token = access_token
        self._expires_at = time.monotonic() + cache_seconds

        return access_token
