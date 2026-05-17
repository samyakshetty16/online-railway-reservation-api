from sqlalchemy.orm import Session
from app.models.models import Passenger


class PassengerRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, passenger: Passenger) -> Passenger:
        self.db.add(passenger)
        self.db.commit()
        self.db.refresh(passenger)
        return passenger

    def get_by_reservation_id(self, reservation_id: int) -> list[Passenger]:
        return self.db.query(Passenger).filter(
            Passenger.reservation_id == reservation_id
        ).all()
