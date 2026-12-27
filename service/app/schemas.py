from datetime import datetime
from enum import StrEnum
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    FiniteFloat,
    StringConstraints,
    model_validator,
)

Score = Annotated[float, Field(ge=0, le=1)]
Identifier = Annotated[
    str, StringConstraints(pattern=r"^[A-Za-z0-9_.-]+$", max_length=50)
]
ParamName = Annotated[str, StringConstraints(min_length=1, max_length=100)]
ParamValue = bool | int | FiniteFloat | str | None


class Dataset(StrEnum):
    ULB = "ulb"
    SPARKOV = "sparkov"
    PAYSIM = "paysim"


class ExperimentStatus(StrEnum):
    BASELINE = "baseline"
    CANDIDATE = "candidate"
    SELECTED = "selected"
    REJECTED = "rejected"


class InfoResponse(BaseModel):
    name: str
    version: str
    description: str
    datasets: list[Dataset]
    main_metric: str


class HealthResponse(BaseModel):
    status: str


class ErrorResponse(BaseModel):
    detail: str


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=200)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class MetricSet(BaseModel):
    pr_auc: Score
    roc_auc: Score
    recall_at_p90: Score
    recall_at_p50: Score


class ConfidenceInterval(BaseModel):
    low: Score
    high: Score

    @model_validator(mode="after")
    def check_order(self) -> Self:
        if self.low > self.high:
            raise ValueError("low must not exceed high")
        return self


class ExperimentMetrics(BaseModel):
    validation: MetricSet
    test: MetricSet | None = None
    test_pr_auc_ci: ConfidenceInterval | None = None


class ExperimentCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "name": "xgb_depth_8",
                "dataset": "paysim",
                "algorithm": "xgboost",
                "status": "candidate",
                "description": "XGBoost с глубиной 8",
                "params": {"max_depth": 8, "learning_rate": 0.1},
                "metrics": {
                    "validation": {
                        "pr_auc": 0.88,
                        "roc_auc": 0.99,
                        "recall_at_p90": 0.79,
                        "recall_at_p50": 0.9,
                    }
                },
            }
        },
    )

    name: Identifier
    dataset: Dataset
    algorithm: Identifier
    status: ExperimentStatus = ExperimentStatus.CANDIDATE
    description: str = Field(default="", max_length=1000, pattern=r"^[^\x00]*$")
    params: dict[ParamName, ParamValue]
    metrics: ExperimentMetrics
    source_notebook: Identifier | None = None


class ExperimentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    dataset: Dataset
    algorithm: str
    status: ExperimentStatus
    description: str
    params: dict[str, ParamValue]
    metrics: ExperimentMetrics
    source_notebook: str | None
    created_at: datetime


class ExperimentPage(BaseModel):
    items: list[ExperimentResponse]
    total: int
    limit: int
    offset: int


class ExperimentFilters(BaseModel):
    dataset: Dataset | None = None
    algorithm: Identifier | None = None
    status: ExperimentStatus | None = None
