from decouple import config, Csv
from pathlib import Path
from typing import cast

DATABASE_STRING: str = cast(
    str, config("DATABASE_STRING", cast=str, default="sqlite+pysqlite:///./test.db")
)

KEYCLOAK_CLIENT_ID: str = cast(str, config("KEYCLOAK_CLIENT_ID", cast=str))
KEYCLOAK_CLIENT_SECRET: str = cast(str, config("KEYCLOAK_CLIENT_SECRET", cast=str))
KEYCLOAK_REALM: str = cast(str, config("KEYCLOAK_REALM", cast=str))
KEYCLOAK_URL: str = cast(str, config("KEYCLOAK_URL", cast=str))
KEYCLOAK_TOKEN_URL = (
    f"{KEYCLOAK_URL.rstrip("/")}/realms/{KEYCLOAK_REALM}/protocol/openid-connect/token"
)

JWT_ISSUER = f"{KEYCLOAK_URL.rstrip("/")}/realms/{KEYCLOAK_REALM}"
JWT_CERTS_URL = f"{JWT_ISSUER}/protocol/openid-connect/certs"
JWT_CACHE_KEYS = config("JWT_CACHE_KEYS", cast=bool, default=True)
JWT_CACHE_LIFESPAN = config("JWT_CACHE_LIFESPAN", cast=int, default=600)
JWT_ALGORITMS = cast(
    list[str],
    config(
        "JWT_ALGORITMS",
        cast=Csv(),
        default="RS256",
    ),
)
JWT_AUDIENCE = cast(
    list[str],
    config(
        "JWT_AUDIENCE",
        cast=Csv(),
        default="account",
    ),
)

BASE_DIR = str(Path(__file__).resolve().parent.parent.parent)
STORAGE_ROOT = "media"

CORS_ORIGINS = cast(list[str], config("CORS_ORIGINS", cast=Csv()))
