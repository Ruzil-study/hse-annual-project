import os
from datetime import datetime, timedelta, timezone
from secrets import compare_digest

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from app.schemas import Token


oauth2 = OAuth2PasswordBearer(tokenUrl="token")


def unauthorized():
    return HTTPException(401, "Требуется авторизация", headers={"WWW-Authenticate": "Bearer"})


def issue_token(username: str, password: str) -> Token:
    if username != "admin" or not compare_digest(password.encode(), os.environ["ADMIN_PASSWORD"].encode()):
        raise unauthorized()
    expires = datetime.now(timezone.utc) + timedelta(hours=1)
    token = jwt.encode({"sub": username, "exp": expires}, os.environ["JWT_SECRET"], algorithm="HS256")
    return Token(access_token=token)


def require_admin(token: str = Depends(oauth2)):
    try:
        claims = jwt.decode(token, os.environ["JWT_SECRET"], algorithms=["HS256"],
                            options={"require": ["sub", "exp"]})
    except jwt.InvalidTokenError:
        raise unauthorized() from None
    if claims["sub"] != "admin":
        raise unauthorized()
