from datetime import datetime
from sqlalchemy.orm import Session
from app.models.models import Train


class TrainRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, train_id: int) -> Train | None:
        return self.db.query(Train).filter(Train.id == train_id).first()

    def get_by_train_number(self, train_number: str) -> Train | None:
        return self.db.query(Train).filter(Train.train_number == train_number).first()

    def get_all(self) -> list[Train]:
        return self.db.query(Train).all()

    def search(self, source: str, destination: str, travel_date: datetime) -> list[Train]:
        return self.db.query(Train).filter(
            Train.source == source,
            Train.destination == destination,
        ).all()

    def add(self, train: Train) -> Train:
        self.db.add(train)
        self.db.commit()
        self.db.refresh(train)
        return train

    def update(self, train: Train) -> bool:
        self.db.commit()
        self.db.refresh(train)
        return True

    def delete(self, train_number: str) -> bool:
        train = self.get_by_train_number(train_number)
        if not train:
            return False
        self.db.delete(train)
        self.db.commit()
        return True
