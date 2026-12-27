from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Experiment
from app.schemas import ExperimentFilters


class ExperimentRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def find(
        self, filters: ExperimentFilters, limit: int, offset: int
    ) -> tuple[Sequence[Experiment], int]:
        conditions = [
            getattr(Experiment, field) == value
            for field, value in filters.model_dump(exclude_none=True).items()
        ]
        total = self.session.scalar(
            select(func.count()).select_from(Experiment).where(*conditions)
        )
        items = self.session.scalars(
            select(Experiment)
            .where(*conditions)
            .order_by(Experiment.id)
            .limit(limit)
            .offset(offset)
        ).all()
        return items, total

    def get(self, experiment_id: int) -> Experiment | None:
        return self.session.get(Experiment, experiment_id)

    def exists(self, dataset: str, name: str) -> bool:
        query = select(Experiment.id).where(
            Experiment.dataset == dataset, Experiment.name == name
        )
        return self.session.scalar(query) is not None

    def add(self, experiment: Experiment) -> None:
        self.session.add(experiment)

    def delete(self, experiment: Experiment) -> None:
        self.session.delete(experiment)

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()
