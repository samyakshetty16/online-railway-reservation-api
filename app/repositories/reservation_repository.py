from sqlalchemy.orm import Session
from app.models.models import Reservation


class ReservationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, reservation_id: int) -> Reservation | None:
        return self.db.query(Reservation).filter(Reservation.id == reservation_id).first()

    def get_by_pnr(self, pnr: str) -> Reservation | None:
        return self.db.query(Reservation).filter(Reservation.pnr == pnr).first()

    def get_by_user_id(self, user_id: int) -> list[Reservation]:
        return self.db.query(Reservation).filter(Reservation.user_id == user_id).all()

    def add(self, reservation: Reservation) -> Reservation:
        self.db.add(reservation)
        self.db.commit()
        self.db.refresh(reservation)
        return reservation

    def update(self, reservation: Reservation) -> Reservation:
        self.db.commit()
        self.db.refresh(reservation)
        return reservation

    def delete(self, reservation_id: int) -> None:
        reservation = self.get_by_id(reservation_id)
        if reservation:
            self.db.delete(reservation)
            self.db.commit()
