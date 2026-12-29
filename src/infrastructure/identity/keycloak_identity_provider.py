import httpx
from uuid import UUID
from application.interfaces.identity_provider import IdentityProvider
from application.exceptions import (
    IdentityAlreadyExistsError,
    IdentityProviderError,
    IdentityNotFoundError,
)
from infrastructure.identity.token_provider import TokenProvider


class KeycloakIdentityProvider(IdentityProvider):
    def __init__(
        self,
        http_client: httpx.Client,
        token_provider: TokenProvider,
        server_url: str,
        realm: str,
    ) -> None:
        self.http_client = http_client
        self.token_provider = token_provider

        self.users_url = f"{server_url.rstrip('/')}/admin/realms/{realm}/users"

    def create_user(
        self, first_name: str, last_name: str, email: str, password: str
    ) -> UUID:
        token = self.token_provider.get_access_token()
        data = {
            "firstName": first_name,
            "lastName": last_name,
            "username": email,
            "email": email,
            "enabled": True,
            "emailVerified": False,
            "credentials": [{"type": "password", "value": password, "temporary": True}],
        }

        try:
            response = self.http_client.post(
                self.users_url,
                headers={
                    "Authorization": f"Bearer {token}",
                },
                json=data,
            )
        except httpx.RequestError as e:
            raise IdentityProviderError(
                "Unable to communicate with identity provider."
            ) from e

        if response.status_code == 409:
            raise IdentityAlreadyExistsError(f"Identity already exists: {email}")
        elif response.status_code == 403:
            raise IdentityProviderError(f"Authorization error.")
        elif response.status_code == 500:
            raise IdentityProviderError(
                "Something went wrong with the identity provider."
            )

        location = response.headers["Location"]

        return UUID(location.rstrip("/").split("/")[-1])

    def delete_user(self, user_id: str) -> None:
        token = self.token_provider.get_access_token()

        response = self.http_client.delete(
            f"{self.users_url}/{user_id}",
            headers={
                "Authorization": f"Bearer {token}",
            },
        )

        if response.status_code == 404:
            raise IdentityNotFoundError(f"Identity not found: {user_id}")
        elif response.status_code == 403:
            raise IdentityProviderError(f"Authorization error.")
