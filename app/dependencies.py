from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.user_repository import UserRepository
from app.repositories.train_repository import TrainRepository
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.passenger_repository import PassengerRepository
from app.repositories.payment_repository import PaymentRepository
from app.repositories.cancellation_repository import CancellationRepository
from app.services.auth_service import AuthService
from app.services.train_service import TrainService
from app.services.reservation_service import ReservationService
from app.services.email_service import EmailService


def get_user_repo(db: Session = Depends(get_db)) -> UserRepository:
    return UserRepository(db)


def get_train_repo(db: Session = Depends(get_db)) -> TrainRepository:
    return TrainRepository(db)


def get_reservation_repo(db: Session = Depends(get_db)) -> ReservationRepository:
    return ReservationRepository(db)


def get_passenger_repo(db: Session = Depends(get_db)) -> PassengerRepository:
    return PassengerRepository(db)


def get_payment_repo(db: Session = Depends(get_db)) -> PaymentRepository:
    return PaymentRepository(db)


def get_cancellation_repo(db: Session = Depends(get_db)) -> CancellationRepository:
    return CancellationRepository(db)


def get_auth_service(user_repo: UserRepository = Depends(get_user_repo)) -> AuthService:
    return AuthService(user_repo)


def get_train_service(train_repo: TrainRepository = Depends(get_train_repo)) -> TrainService:
    return TrainService(train_repo)


def get_email_service() -> EmailService:
    return EmailService()


def get_reservation_service(
    db: Session = Depends(get_db),
) -> ReservationService:
    return ReservationService(
        reservation_repo=ReservationRepository(db),
        train_repo=TrainRepository(db),
        payment_repo=PaymentRepository(db),
        user_repo=UserRepository(db),
        passenger_repo=PassengerRepository(db),
        cancellation_repo=CancellationRepository(db),
    )
