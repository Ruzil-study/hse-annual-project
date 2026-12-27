import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Experiment
from app.repository import ExperimentRepository
from app.schemas import ExperimentCreate

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "experiments.json"


def seed(session: Session, path: Path = DATA_PATH) -> int:
    repository = ExperimentRepository(session)
    records = json.loads(path.read_text(encoding="utf-8"))
    added = 0
    for record in records:
        data = ExperimentCreate.model_validate(record)
        if repository.exists(data.dataset, data.name):
            continue
        repository.add(Experiment(**data.model_dump(mode="json")))
        added += 1
    repository.commit()
    return added


def main() -> None:
    with SessionLocal() as session:
        print(f"Добавлено экспериментов: {seed(session)}")


if __name__ == "__main__":
    main()
