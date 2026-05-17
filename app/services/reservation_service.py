import uuid
from datetime import datetime, timezone
from decimal import Decimal
from app.middleware.exceptions import NotFoundException, BusinessRuleException
from app.models.models import Reservation, Passenger, Payment, Cancellation
from app.repositories.cancellation_repository import CancellationRepository
from app.repositories.passenger_repository import PassengerRepository
from app.repositories.payment_repository import PaymentRepository
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.train_repository import TrainRepository
from app.repositories.user_repository import UserRepository
from app.schemas.schemas import (
    ReservationRequestDto, ReservationConfirmationDto,
    PaymentInfoDto, PaymentConfirmationDto, PaymentCalculationResponseDto,
    CancellationConfirmationDto, PassengerDetailDto,
)


class ReservationService:
    def __init__(
        self,
        reservation_repo: ReservationRepository,
        train_repo: TrainRepository,
        payment_repo: PaymentRepository,
        user_repo: UserRepository,
        passenger_repo: PassengerRepository,
        cancellation_repo: CancellationRepository,
    ):
        self.reservation_repo = reservation_repo
        self.train_repo = train_repo
        self.payment_repo = payment_repo
        self.user_repo = user_repo
        self.passenger_repo = passenger_repo
        self.cancellation_repo = cancellation_repo

    def create_reservation(self, username: str, request: ReservationRequestDto) -> ReservationConfirmationDto:
        if len(request.passenger_details) > 6:
            raise BusinessRuleException("A maximum of 6 passengers can be booked in a single reservation.")

        train = self.train_repo.get_by_train_number(request.train_number)
        if not train:
            raise NotFoundException("Train not found.")

        user = self.user_repo.get_by_username(username)
        if not user:
            raise NotFoundException("User not found.")

        pnr = self._generate_pnr()
        reservation = Reservation(
            user_id=user.id,
            username=username,
            train_id=train.id,
            travel_date=request.travel_date,
            class_=request.class_,
            quota=request.quota,
            pnr=pnr,
            status="Pending",
        )
        self.reservation_repo.add(reservation)

        for p in request.passenger_details:
            self.passenger_repo.add(Passenger(
                reservation_id=reservation.id,
                name=p.full_name,
                gender=p.gender,
                age=p.age,
                address=p.address,
            ))

        total = Decimal(str(train.fare)) * len(request.passenger_details)
        return ReservationConfirmationDto(
            status=reservation.status,
            pnr=reservation.pnr,
            total_amount_paid=total,
            passenger_details=request.passenger_details,
        )

    def cancel_reservation(self, pnr: str) -> CancellationConfirmationDto:
        reservation = self.reservation_repo.get_by_pnr(pnr)
        if not reservation:
            raise NotFoundException("Reservation not found.")
        if reservation.status == "Cancelled":
            raise BusinessRuleException("Reservation is already cancelled.")

        reservation.status = "Cancelled"
        self.reservation_repo.update(reservation)

        refund = self._calculate_refund(reservation)
        cancellation = Cancellation(
            reservation_id=reservation.id,
            cancelled_on=datetime.now(timezone.utc),
            refund_amount=refund,
        )
        self.cancellation_repo.add(cancellation)

        passengers = self.passenger_repo.get_by_reservation_id(reservation.id)
        first_passenger = passengers[0] if passengers else None

        return CancellationConfirmationDto(
            pnr=reservation.pnr,
            original_travel_date=reservation.travel_date,
            cancellation_date=cancellation.cancelled_on,
            refund_amount=cancellation.refund_amount,
            passenger_name=first_passenger.name if first_passenger else "N/A",
            email=reservation.username,
        )

    def get_reservations_by_user(self, username: str) -> list[Reservation]:
        user = self.user_repo.get_by_username(username)
        if not user:
            return []
        return self.reservation_repo.get_by_user_id(user.id)

    def calculate_payment(self, pnr: str) -> PaymentCalculationResponseDto:
        reservation = self.reservation_repo.get_by_pnr(pnr)
        if not reservation:
            raise NotFoundException("Reservation not found.")
        if reservation.status == "Cancelled":
            raise BusinessRuleException("Cannot calculate payment for a cancelled reservation.")

        train = self.train_repo.get_by_id(reservation.train_id)
        passengers = self.passenger_repo.get_by_reservation_id(reservation.id)
        count = len(passengers)

        return PaymentCalculationResponseDto(
            pnr=pnr,
            amount=Decimal(str(train.fare)) * count,
            passenger_count=count,
            fare_per_passenger=Decimal(str(train.fare)),
        )

    def process_payment(self, pnr: str, payment_info: PaymentInfoDto) -> PaymentConfirmationDto:
        reservation = self.reservation_repo.get_by_pnr(pnr)
        if not reservation:
            raise NotFoundException("Reservation not found.")
        if reservation.status == "Cancelled":
            raise BusinessRuleException("Cannot process payment for a cancelled reservation.")

        existing = self.payment_repo.get_by_reservation_id(reservation.id)
        if existing:
            raise BusinessRuleException("Payment has already been made for this reservation.")

        if payment_info.method not in ("CreditCard", "DebitCard"):
            raise BusinessRuleException("Invalid payment method.")

        train = self.train_repo.get_by_id(reservation.train_id)
        passengers = self.passenger_repo.get_by_reservation_id(reservation.id)
        amount = Decimal(str(train.fare)) * len(passengers)

        payment = Payment(
            reservation_id=reservation.id,
            card_number=payment_info.card_number,
            bank_name=payment_info.bank,
            payment_method=payment_info.method,
            amount_paid=amount,
            payment_date=datetime.now(timezone.utc),
        )
        self.payment_repo.add(payment)

        reservation.status = "Confirmed"
        self.reservation_repo.update(reservation)

        return PaymentConfirmationDto(
            status=reservation.status,
            pnr=reservation.pnr,
            amount_paid=amount,
            payment_method=payment.payment_method,
            payment_date=payment.payment_date,
        )

    def _calculate_refund(self, reservation: Reservation) -> Decimal:
        train = self.train_repo.get_by_id(reservation.train_id)
        passengers = self.passenger_repo.get_by_reservation_id(reservation.id)
        total = Decimal(str(train.fare)) * len(passengers)
        now = datetime.now(timezone.utc)
        travel = reservation.travel_date
        if travel.tzinfo is None:
            travel = travel.replace(tzinfo=timezone.utc)
        return total * Decimal("0.9") if now < travel else total * Decimal("0.5")

    @staticmethod
    def _generate_pnr() -> str:
        return "PNR" + uuid.uuid4().hex[:8].upper()
