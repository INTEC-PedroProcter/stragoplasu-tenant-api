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
            token = self.token_provider.get_access_token()
            response = self.http_client.post(
                self.users_url,
                headers={
                    "Authorization": f"Bearer {token}",
                },
                json=data,
            )
        except httpx.HTTPError as e:
            raise IdentityProviderError(
                "Unable to communicate with identity provider."
            ) from e

        if response.status_code == 409:
            raise IdentityAlreadyExistsError(f"Identity already exists: {email}")
        if response.status_code in (401, 403):
            raise IdentityProviderError(
                f"Identity provider authorization failed (HTTP {response.status_code})."
            )
        if response.status_code != 201:
            raise IdentityProviderError(
                f"Identity provider returned unexpected HTTP status {response.status_code} while creating a user."
            )

        location = response.headers.get("Location")
        if not location:
            raise IdentityProviderError(
                "Identity provider created the user without returning a Location header."
            )

        try:
            return UUID(location.rstrip("/").split("/")[-1])
        except (ValueError, AttributeError) as e:
            raise IdentityProviderError(
                "Identity provider returned an invalid user identifier."
            ) from e

    def delete_user(self, user_id: str) -> None:
        try:
            token = self.token_provider.get_access_token()
            response = self.http_client.delete(
                f"{self.users_url}/{user_id}",
                headers={
                    "Authorization": f"Bearer {token}",
                },
            )
        except httpx.HTTPError as e:
            raise IdentityProviderError(
                "Unable to communicate with identity provider."
            ) from e

        if response.status_code == 404:
            raise IdentityNotFoundError(f"Identity not found: {user_id}")
        if response.status_code in (401, 403):
            raise IdentityProviderError(
                f"Identity provider authorization failed (HTTP {response.status_code})."
            )
        if not response.is_success:
            raise IdentityProviderError(
                f"Identity provider returned unexpected HTTP status {response.status_code} while deleting a user."
            )
