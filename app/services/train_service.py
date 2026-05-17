from datetime import datetime
from app.models.models import Train
from app.repositories.train_repository import TrainRepository
from app.schemas.schemas import TrainDetailsDto


class TrainService:
    def __init__(self, train_repo: TrainRepository):
        self.train_repo = train_repo

    def get_train_by_number(self, train_number: str) -> Train | None:
        return self.train_repo.get_by_train_number(train_number)

    def get_train_details(self, train_number: str) -> TrainDetailsDto | None:
        train = self.train_repo.get_by_train_number(train_number)
        if not train:
            return None
        return self._to_dto(train)

    def search_trains(self, source: str, destination: str, travel_date: datetime) -> list[TrainDetailsDto]:
        trains = self.train_repo.search(source, destination, travel_date)
        return [self._to_dto(t) for t in trains]

    @staticmethod
    def _to_dto(train: Train) -> TrainDetailsDto:
        return TrainDetailsDto(
            train_number=train.train_number,
            name=train.name,
            source=train.source,
            destination=train.destination,
            departure_time=train.departure_time,
            arrival_time=train.arrival_time,
            fare=train.fare,
            class_=train.class_,
            quota=train.quota,
        )
