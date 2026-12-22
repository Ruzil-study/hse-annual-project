from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Transaction(BaseModel):
    model_config = ConfigDict(
        extra="forbid", allow_inf_nan=False,
        json_schema_extra={"examples": [{
            "TransactionAmt": 28.035, "ProductCD": "C", "C1": 5, "C13": 2, "missing_count": 87,
            "card6": "credit", "DeviceType": "desktop", "D1": 0, "D15": 21, "V257": 3
        }]},
    )

    TransactionAmt: float = Field(gt=0, description="Сумма операции")
    ProductCD: str = Field(min_length=1, description="Код продукта")
    C1: float = Field(ge=0, description="Счётчик C1")
    C13: float = Field(ge=0, description="Счётчик C13")
    missing_count: int = Field(ge=0, le=432, description="Число пропусков среди 432 исходных признаков")
    card6: str | None = Field(default=None, description="Тип карты")
    DeviceType: str | None = Field(default=None, description="Тип устройства")
    D1: float | None = Field(default=None, ge=0, description="Интервал D1")
    D15: float | None = Field(default=None, description="Интервал D15")
    V257: float | None = Field(default=None, description="Анонимный признак V257")


class PredictionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product: str
    fraud_score: float = Field(ge=0, le=1, description="Доля мошеннических операций среди 75 соседей")
    created_at: datetime


class Info(BaseModel):
    description: str
    model: str


class Health(BaseModel):
    status: Literal["ok"]


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class Deleted(BaseModel):
    deleted: int


class Error(BaseModel):
    detail: str
