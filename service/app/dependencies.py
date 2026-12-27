from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.database import get_session
from app.repository import ExperimentRepository
from app.security import InvalidTokenError, decode_access_token
from app.services import ExperimentService

bearer = HTTPBearer(auto_error=False)

SettingsDep = Annotated[Settings, Depends(get_settings)]
SessionDep = Annotated[Session, Depends(get_session)]


def get_experiment_service(session: SessionDep) -> ExperimentService:
    return ExperimentService(ExperimentRepository(session))


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    settings: SettingsDep,
) -> str:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Требуется действительный токен",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    try:
        return decode_access_token(credentials.credentials, settings)
    except InvalidTokenError as error:
        raise unauthorized from error


ExperimentServiceDep = Annotated[ExperimentService, Depends(get_experiment_service)]
