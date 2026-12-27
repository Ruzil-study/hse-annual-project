from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status

from app.dependencies import ExperimentServiceDep, get_current_user
from app.schemas import (
    Dataset,
    ErrorResponse,
    ExperimentCreate,
    ExperimentFilters,
    ExperimentPage,
    ExperimentResponse,
    ExperimentStatus,
    Identifier,
)
from app.services import ExperimentAlreadyExistsError, ExperimentNotFoundError

MAX_INTEGER = 2**31 - 1

router = APIRouter(prefix="/experiments", tags=["experiments"])

ExperimentId = Annotated[int, Path(ge=1, le=MAX_INTEGER)]
NOT_FOUND = {404: {"model": ErrorResponse}}
UNAUTHORIZED = {401: {"model": ErrorResponse}}


def get_filters(
    dataset: Dataset | None = None,
    algorithm: Annotated[Identifier | None, Query()] = None,
    status: ExperimentStatus | None = None,
) -> ExperimentFilters:
    return ExperimentFilters(dataset=dataset, algorithm=algorithm, status=status)


@router.get("", summary="Список экспериментов")
def list_experiments(
    service: ExperimentServiceDep,
    filters: Annotated[ExperimentFilters, Depends(get_filters)],
    limit: Annotated[int, Query(gt=0, le=100)] = 10,
    offset: Annotated[int, Query(ge=0, le=MAX_INTEGER)] = 0,
) -> ExperimentPage:
    return service.get_page(filters, limit, offset)


@router.get(
    "/{experiment_id}",
    summary="Конфигурация и метрики эксперимента",
    response_model=ExperimentResponse,
    responses=NOT_FOUND,
)
def get_experiment(experiment_id: ExperimentId, service: ExperimentServiceDep):
    try:
        return service.get(experiment_id)
    except ExperimentNotFoundError as error:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Эксперимент не найден"
        ) from error


@router.post(
    "",
    summary="Сохранить результат эксперимента",
    status_code=status.HTTP_201_CREATED,
    response_model=ExperimentResponse,
    responses={**UNAUTHORIZED, 409: {"model": ErrorResponse}},
    dependencies=[Depends(get_current_user)],
)
def create_experiment(data: ExperimentCreate, service: ExperimentServiceDep):
    try:
        return service.create(data)
    except ExperimentAlreadyExistsError as error:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "Эксперимент с таким именем для этого датасета уже существует",
        ) from error


@router.delete(
    "/{experiment_id}",
    summary="Удалить эксперимент",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={**UNAUTHORIZED, **NOT_FOUND},
    dependencies=[Depends(get_current_user)],
)
def delete_experiment(
    experiment_id: ExperimentId, service: ExperimentServiceDep
) -> None:
    try:
        service.delete(experiment_id)
    except ExperimentNotFoundError as error:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Эксперимент не найден"
        ) from error
