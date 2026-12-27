import os
from datetime import datetime
from functools import cache

from sqlalchemy import DateTime, Text, URL, create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(primary_key=True)
    product: Mapped[str] = mapped_column(Text)
    fraud_score: Mapped[float]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


@cache
def get_engine():
    url = os.getenv("DATABASE_URL") or URL.create(
        "postgresql+psycopg", username="antifraud", password=os.environ["POSTGRES_PASSWORD"],
        host="db", database="antifraud",
    )
    return create_engine(url)


def get_db():
    with Session(get_engine()) as db:
        yield db
