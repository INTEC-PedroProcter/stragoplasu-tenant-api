import jwt
from jwt import PyJWKClient
from infrastructure.config import env

jwks_client = PyJWKClient(
    env.JWT_CERTS_URL, cache_keys=env.JWT_CACHE_KEYS, lifespan=env.JWT_CACHE_LIFESPAN
)


def decode_jwt_token(token: str) -> dict:
    signing_key = jwks_client.get_signing_key_from_jwt(token)

    payload = jwt.decode(
        token,
        signing_key.key,
        algorithms=env.JWT_ALGORITMS,
        audience=env.KEYCLOAK_CLIENT_ID,
        issuer=env.JWT_ISSUER,
    )

    return payload
