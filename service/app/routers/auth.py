from fastapi import APIRouter, HTTPException, status

from app.dependencies import SettingsDep
from app.schemas import ErrorResponse, LoginRequest, TokenResponse
from app.security import create_access_token, verify_credentials

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/login",
    summary="Получить JWT",
    responses={401: {"model": ErrorResponse}},
)
def login(data: LoginRequest, settings: SettingsDep) -> TokenResponse:
    if not verify_credentials(data.username, data.password, settings):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверное имя пользователя или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(
        access_token=create_access_token(data.username, settings),
        expires_in=settings.jwt_expire_minutes * 60,
    )
