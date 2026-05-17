from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey
from app.database import Base


class User(Base):
    __tablename__ = "Users"

    id = Column("Id", Integer, primary_key=True, index=True)
    username = Column("Username", String(50), unique=True, nullable=False)
    email = Column("Email", String(255), unique=True, nullable=False)
    password_hash = Column("PasswordHash", String(255), nullable=False)
    role = Column("Role", String(20), nullable=False, default="Passenger")  # Passenger | Admin


class Train(Base):
    __tablename__ = "Trains"

    id = Column("Id", Integer, primary_key=True, index=True)
    train_number = Column("TrainNumber", String(10), unique=True, nullable=False)
    name = Column("Name", String(100), nullable=False)
    source = Column("Source", String(50), nullable=False)
    destination = Column("Destination", String(50), nullable=False)
    departure_time = Column("DepartureTime", DateTime, nullable=False)
    arrival_time = Column("ArrivalTime", DateTime, nullable=False)
    fare = Column("Fare", Numeric(10, 2), nullable=False)
    class_ = Column("Class", String(20), nullable=False)
    quota = Column("Quota", String(30), nullable=False)


class Reservation(Base):
    __tablename__ = "Reservations"

    id = Column("Id", Integer, primary_key=True, index=True)
    user_id = Column("UserId", Integer, ForeignKey("Users.Id"), nullable=False)
    username = Column("Username", String(50), nullable=False)
    train_id = Column("TrainId", Integer, ForeignKey("Trains.Id"), nullable=False)
    travel_date = Column("TravelDate", DateTime, nullable=False)
    class_ = Column("Class", String(20), nullable=False)
    quota = Column("Quota", String(30), nullable=False)
    pnr = Column("PNR", String(20), unique=True, nullable=False)
    status = Column("Status", String(20), nullable=False, default="Pending")  # Pending | Confirmed | Cancelled


class Passenger(Base):
    __tablename__ = "Passengers"

    id = Column("Id", Integer, primary_key=True, index=True)
    reservation_id = Column("ReservationId", Integer, ForeignKey("Reservations.Id"), nullable=False)
    name = Column("Name", String(100), nullable=False)
    gender = Column("Gender", String(10), nullable=False)
    age = Column("Age", Integer, nullable=False)
    address = Column("Address", String(250), nullable=False)


class Payment(Base):
    __tablename__ = "Payments"

    id = Column("Id", Integer, primary_key=True, index=True)
    reservation_id = Column("ReservationId", Integer, ForeignKey("Reservations.Id"), nullable=False)
    card_number = Column("CardNumber", String(16), nullable=False)
    bank_name = Column("BankName", String(50), nullable=False)
    payment_method = Column("PaymentMethod", String(20), nullable=False)  # CreditCard | DebitCard
    amount_paid = Column("AmountPaid", Numeric(10, 2), nullable=False)
    payment_date = Column("PaymentDate", DateTime, nullable=False)


class Cancellation(Base):
    __tablename__ = "Cancellations"

    id = Column("Id", Integer, primary_key=True, index=True)
    reservation_id = Column("ReservationId", Integer, ForeignKey("Reservations.Id"), nullable=False)
    cancelled_on = Column("CancelledOn", DateTime, nullable=False)
    refund_amount = Column("RefundAmount", Numeric(10, 2), nullable=False)
