from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from app.dependencies import get_reservation_service, get_train_service, get_train_repo, get_email_service
from app.repositories.train_repository import TrainRepository
from app.schemas.schemas import (
    ReservationRequestDto, CancellationRequestDto, PaymentInfoDto,
)
from app.services.email_service import EmailService
from app.services.jwt_service import require_passenger, get_current_user
from app.services.reservation_service import ReservationService
from app.services.train_service import TrainService

router = APIRouter(prefix="/api/passenger", tags=["Passenger"])

_auth = Depends(require_passenger)


@router.post("/book-ticket", dependencies=[_auth])
async def book_ticket(
    request: ReservationRequestDto,
    current_user: dict = Depends(require_passenger),
    reservation_service: ReservationService = Depends(get_reservation_service),
    email_service: EmailService = Depends(get_email_service),
):
    username = current_user.get("sub")
    email = current_user.get("email")

    confirmation = reservation_service.create_reservation(username, request)

    subject = f"Ticket Confirmation - PNR {confirmation.pnr}"
    passenger_list = "".join(
        f"<li>{p.full_name}, Age: {p.age}, Gender: {p.gender}</li>"
        for p in confirmation.passenger_details
    )
    body = f"""
        <h2>Ticket Confirmed</h2>
        <p><strong>PNR:</strong> {confirmation.pnr}</p>
        <p><strong>Status:</strong> {confirmation.status}</p>
        <p><strong>Total Fare:</strong> ₹{confirmation.total_amount_paid}</p>
        <h3>Passenger Details:</h3>
        <ul>{passenger_list}</ul>
    """
    await email_service.send_confirmation_email(email, subject, body)
    return confirmation


@router.post("/cancel", dependencies=[_auth])
async def cancel(
    request: CancellationRequestDto,
    current_user: dict = Depends(require_passenger),
    reservation_service: ReservationService = Depends(get_reservation_service),
    email_service: EmailService = Depends(get_email_service),
):
    email = current_user.get("email")
    cancellation = reservation_service.cancel_reservation(request.pnr)

    subject = f"Ticket Cancellation - PNR {cancellation.pnr}"
    body = f"""
        <h2>Ticket Cancelled</h2>
        <p><strong>PNR:</strong> {cancellation.pnr}</p>
        <p><strong>Original Travel Date:</strong> {cancellation.original_travel_date.strftime('%d %b %Y')}</p>
        <p><strong>Cancellation Date:</strong> {cancellation.cancellation_date.strftime('%d %b %Y')}</p>
        <p><strong>Refund Amount:</strong> ₹{cancellation.refund_amount}</p>
        <p><strong>Passenger:</strong> {cancellation.passenger_name}</p>
    """
    await email_service.send_confirmation_email(email, subject, body)
    return {"message": "Reservation cancelled successfully."}


@router.get("/calculate-payment", dependencies=[_auth])
def calculate_payment(
    pnr: str = Query(...),
    reservation_service: ReservationService = Depends(get_reservation_service),
):
    return reservation_service.calculate_payment(pnr)


@router.post("/pay", dependencies=[_auth])
async def pay(
    pnr: str = Query(...),
    payment_info: PaymentInfoDto = ...,
    current_user: dict = Depends(require_passenger),
    reservation_service: ReservationService = Depends(get_reservation_service),
    email_service: EmailService = Depends(get_email_service),
):
    email = current_user.get("email")
    confirmation = reservation_service.process_payment(pnr, payment_info)

    subject = f"Payment Successful - PNR {confirmation.pnr}"
    body = f"""
        <h2>Payment Confirmation</h2>
        <p><strong>PNR:</strong> {confirmation.pnr}</p>
        <p><strong>Amount Paid:</strong> ₹{confirmation.amount_paid}</p>
        <p><strong>Payment Method:</strong> {confirmation.payment_method}</p>
        <p><strong>Payment Date:</strong> {confirmation.payment_date.strftime('%d %b %Y %H:%M')}</p>
    """
    await email_service.send_confirmation_email(email, subject, body)
    return confirmation


@router.get("/search")
def search_trains(
    source: str,
    destination: str,
    travel_date: datetime,
    train_service: TrainService = Depends(get_train_service),
):
    return train_service.search_trains(source, destination, travel_date)


@router.get("/reservations", dependencies=[_auth])
def get_reservations(
    current_user: dict = Depends(require_passenger),
    reservation_service: ReservationService = Depends(get_reservation_service),
):
    username = current_user.get("sub")
    return reservation_service.get_reservations_by_user(username)


@router.get("/details/{train_number}")
def get_train_details(
    train_number: str,
    train_service: TrainService = Depends(get_train_service),
):
    details = train_service.get_train_details(train_number)
    if not details:
        raise HTTPException(status_code=404, detail="Train not found.")
    return details


@router.get("/all-trains", dependencies=[_auth])
def get_all_trains(train_repo: TrainRepository = Depends(get_train_repo)):
    return train_repo.get_all()
