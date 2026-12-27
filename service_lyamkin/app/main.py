from contextlib import asynccontextmanager

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth import issue_token, require_admin
from app.db import Base, Prediction, get_db, get_engine
from app.model import load_model
from app.schemas import Deleted, Error, Health, Info, PredictionOut, Token, Transaction


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_model()
    Base.metadata.create_all(get_engine())
    yield


app = FastAPI(title="Антифрод", version="1.0", lifespan=lifespan,
              description="Оценка риска одной транзакции. Для удаления истории войдите через Authorize.")
auth_error = {401: {"model": Error, "description": "Требуется действительный токен или верный пароль"}}


@app.get("/info", summary="Назначение сервиса")
def info() -> Info:
    return Info(description="Ранжирование транзакций IEEE-CIS по риску мошенничества",
                model="KNN, 75 соседей, равные веса")


@app.get("/health", summary="Готовность модели и базы", responses={503: {"model": Error}})
def health(db: Session = Depends(get_db)) -> Health:
    try:
        db.scalar(select(Prediction.id).limit(1))
    except SQLAlchemyError:
        raise HTTPException(503, "История предсказаний недоступна") from None
    return Health(status="ok")


@app.post("/token", summary="Получить JWT на один час", responses=auth_error)
def token(form: OAuth2PasswordRequestForm = Depends()) -> Token:
    return issue_token(form.username, form.password)


@app.post("/forward", status_code=201, summary="Оценить транзакцию и сохранить результат")
def forward(transaction: Transaction, db: Session = Depends(get_db)) -> PredictionOut:
    data = pd.DataFrame([transaction.model_dump()])
    score = load_model().predict_proba(data)[0, 1]
    row = Prediction(product=transaction.ProductCD, fraud_score=float(score))
    db.add(row)
    db.commit()
    db.refresh(row)
    return PredictionOut.model_validate(row)


@app.get("/history", summary="История предсказаний, сначала новые")
def history(product: str | None = None, limit: int = Query(20, ge=1, le=100),
            offset: int = Query(0, ge=0), db: Session = Depends(get_db)) -> list[PredictionOut]:
    query = select(Prediction)
    if product is not None:
        query = query.where(Prediction.product == product)
    rows = db.scalars(query.order_by(Prediction.id.desc()).limit(limit).offset(offset))
    return [PredictionOut.model_validate(row) for row in rows]


@app.delete("/history", summary="Удалить всю историю", dependencies=[Depends(require_admin)],
            responses=auth_error)
def clear_history(db: Session = Depends(get_db)) -> Deleted:
    result = db.execute(delete(Prediction))
    db.commit()
    return Deleted(deleted=result.rowcount)
