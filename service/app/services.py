from sqlalchemy.exc import IntegrityError

from app.models import Experiment
from app.repository import ExperimentRepository
from app.schemas import (
    ExperimentCreate,
    ExperimentFilters,
    ExperimentPage,
    ExperimentResponse,
)


class ExperimentNotFoundError(Exception):
    pass


class ExperimentAlreadyExistsError(Exception):
    pass


class ExperimentService:
    def __init__(self, repository: ExperimentRepository) -> None:
        self.repository = repository

    def get_page(
        self, filters: ExperimentFilters, limit: int, offset: int
    ) -> ExperimentPage:
        items, total = self.repository.find(filters, limit, offset)
        return ExperimentPage(
            items=[ExperimentResponse.model_validate(item) for item in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    def get(self, experiment_id: int) -> Experiment:
        experiment = self.repository.get(experiment_id)
        if experiment is None:
            raise ExperimentNotFoundError
        return experiment

    def create(self, data: ExperimentCreate) -> Experiment:
        experiment = Experiment(**data.model_dump(mode="json"))
        self.repository.add(experiment)
        try:
            self.repository.commit()
        except IntegrityError as error:
            self.repository.rollback()
            raise ExperimentAlreadyExistsError from error
        return experiment

    def delete(self, experiment_id: int) -> None:
        self.repository.delete(self.get(experiment_id))
        self.repository.commit()
