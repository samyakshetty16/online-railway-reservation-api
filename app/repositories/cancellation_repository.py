from sqlalchemy.orm import Session
from app.models.models import Cancellation


class CancellationRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, cancellation: Cancellation) -> Cancellation:
        self.db.add(cancellation)
        self.db.commit()
        self.db.refresh(cancellation)
        return cancellation

    def get_by_reservation_id(self, reservation_id: int) -> Cancellation | None:
        return self.db.query(Cancellation).filter(
            Cancellation.reservation_id == reservation_id
        ).first()
