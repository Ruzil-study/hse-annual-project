import os

os.environ.update(
    POSTGRES_DB="unused",
    POSTGRES_USER="unused",
    POSTGRES_PASSWORD="unused",
    JWT_SECRET="test-secret-with-at-least-32-characters",
    JWT_EXPIRE_MINUTES="5",
    API_USERNAME="tester",
    API_PASSWORD="test-password",
)

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_session
from app.main import app
from app.models import Experiment


def build_experiment(name: str, dataset: str, algorithm: str, status: str):
    scores = {
        "pr_auc": 0.8,
        "roc_auc": 0.95,
        "recall_at_p90": 0.7,
        "recall_at_p50": 0.85,
    }
    return Experiment(
        name=name,
        dataset=dataset,
        algorithm=algorithm,
        status=status,
        description="Тестовый эксперимент",
        params={"max_depth": 3},
        metrics={"validation": scores, "test": None, "test_pr_auc_ci": None},
    )


@pytest.fixture
def session_factory():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    with factory() as session:
        session.add_all(
            [
                build_experiment("xgb_a", "ulb", "xgboost", "selected"),
                build_experiment("iso_a", "ulb", "isolation_forest", "baseline"),
                build_experiment("xgb_b", "paysim", "xgboost", "candidate"),
                build_experiment("xgb_c", "paysim", "xgboost", "rejected"),
                build_experiment("xgb_d", "sparkov", "xgboost", "selected"),
            ]
        )
        session.commit()
    yield factory
    engine.dispose()


@pytest.fixture
def client(session_factory):
    def override_session():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client):
    response = client.post(
        "/auth/login", json={"username": "tester", "password": "test-password"}
    )
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def session(session_factory) -> Session:
    with session_factory() as session:
        yield session
