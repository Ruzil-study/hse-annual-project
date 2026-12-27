from fastapi import APIRouter

from app.schemas import Dataset, HealthResponse, InfoResponse

router = APIRouter(tags=["info"])


@router.get("/info", summary="Описание сервиса")
def get_info() -> InfoResponse:
    return InfoResponse(
        name="Fraud Experiments API",
        version="1.0.0",
        description=(
            "Конфигурации и метрики экспериментов "
            "по обнаружению мошеннических транзакций"
        ),
        datasets=list(Dataset),
        main_metric="pr_auc",
    )


@router.get("/health", summary="Проверка доступности")
def get_health() -> HealthResponse:
    return HealthResponse(status="ok")
