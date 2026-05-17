from sqlalchemy.orm import Session
from app.models.models import Payment


class PaymentRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, payment: Payment) -> Payment:
        self.db.add(payment)
        self.db.commit()
        self.db.refresh(payment)
        return payment

    def get_by_reservation_id(self, reservation_id: int) -> Payment | None:
        return self.db.query(Payment).filter(
            Payment.reservation_id == reservation_id
        ).first()
