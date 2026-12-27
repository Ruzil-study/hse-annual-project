from datetime import UTC, datetime, timedelta
from hmac import compare_digest

import jwt

from app.config import Settings

ALGORITHM = "HS256"


class InvalidTokenError(Exception):
    pass


def verify_credentials(username: str, password: str, settings: Settings) -> bool:
    username_matches = compare_digest(
        username.encode(), settings.api_username.encode()
    )
    password_matches = compare_digest(
        password.encode(), settings.api_password.get_secret_value().encode()
    )
    return username_matches and password_matches


def create_access_token(username: str, settings: Settings) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": username,
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),
    }
    return jwt.encode(
        payload, settings.jwt_secret.get_secret_value(), algorithm=ALGORITHM
    )


def decode_access_token(token: str, settings: Settings) -> str:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret.get_secret_value(),
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
    except jwt.InvalidTokenError as error:
        raise InvalidTokenError from error
    if payload["sub"] != settings.api_username:
        raise InvalidTokenError
    return payload["sub"]
