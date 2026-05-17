from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
import re


# ── Auth ──────────────────────────────────────────────────────────────────────

class UserRegisterDto(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6, max_length=100)
    confirm_password: str

    @field_validator("password")
    @classmethod
    def password_complexity(cls, v: str) -> str:
        pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{6,}$"
        if not re.match(pattern, v):
            raise ValueError(
                "Password must contain at least one uppercase letter, one lowercase letter, "
                "one digit, and one special character."
            )
        return v

    @model_validator(mode="after")
    def passwords_match(self) -> "UserRegisterDto":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


class LoginDto(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=6, max_length=100)


class TokenResponseDto(BaseModel):
    token: str
    username: str
    role: str


# ── Train ─────────────────────────────────────────────────────────────────────

class TrainCreateDto(BaseModel):
    train_number: str = Field(min_length=5, max_length=10)
    name: str = Field(max_length=100)
    source: str = Field(max_length=50)
    destination: str = Field(max_length=50)
    departure_time: datetime
    arrival_time: datetime
    fare: Decimal = Field(ge=0)
    class_: str = Field(alias="class")
    quota: str

    @field_validator("class_")
    @classmethod
    def validate_class(cls, v: str) -> str:
        if v not in ("AC", "Sleeper"):
            raise ValueError("Class must be 'AC' or 'Sleeper'.")
        return v

    @field_validator("quota")
    @classmethod
    def validate_quota(cls, v: str) -> str:
        if v not in ("General", "Ladies", "Senior Citizen"):
            raise ValueError("Quota must be 'General', 'Ladies', or 'Senior Citizen'.")
        return v

    model_config = {"populate_by_name": True}


class TrainUpdateDto(TrainCreateDto):
    pass


class TrainDetailsDto(BaseModel):
    train_number: str
    name: str
    source: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    fare: Decimal
    class_: str = Field(alias="class", serialization_alias="class")
    quota: str

    model_config = {"populate_by_name": True}


# ── Passenger ─────────────────────────────────────────────────────────────────

class PassengerDetailDto(BaseModel):
    full_name: str = Field(max_length=100)
    gender: str
    age: int = Field(ge=0, le=120)
    address: str = Field(max_length=250)

    @field_validator("gender")
    @classmethod
    def validate_gender(cls, v: str) -> str:
        if v not in ("Male", "Female", "Other"):
            raise ValueError("Gender must be 'Male', 'Female', or 'Other'.")
        return v


# ── Payment ───────────────────────────────────────────────────────────────────

class PaymentInfoDto(BaseModel):
    method: str
    card_number: str = Field(min_length=12, max_length=16)
    bank: str = Field(max_length=50)

    @field_validator("method")
    @classmethod
    def validate_method(cls, v: str) -> str:
        if v not in ("CreditCard", "DebitCard", "UPI", "NetBanking"):
            raise ValueError("Payment method must be CreditCard, DebitCard, UPI, or NetBanking.")
        return v

    @field_validator("card_number")
    @classmethod
    def validate_card(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("Card number must contain only digits.")
        return v


class PaymentConfirmationDto(BaseModel):
    status: str
    pnr: str
    amount_paid: Decimal
    payment_method: str
    payment_date: datetime


class PaymentCalculationResponseDto(BaseModel):
    pnr: str
    amount: Decimal
    passenger_count: int
    fare_per_passenger: Decimal


# ── Reservation ───────────────────────────────────────────────────────────────

class ReservationRequestDto(BaseModel):
    train_number: str = Field(max_length=10)
    travel_date: datetime
    class_: str = Field(alias="class")
    quota: str
    passenger_details: List[PassengerDetailDto] = Field(min_length=1)

    @field_validator("class_")
    @classmethod
    def validate_class(cls, v: str) -> str:
        if v not in ("AC", "Sleeper"):
            raise ValueError("Class must be 'AC' or 'Sleeper'.")
        return v

    @field_validator("quota")
    @classmethod
    def validate_quota(cls, v: str) -> str:
        if v not in ("General", "Ladies", "Senior Citizen"):
            raise ValueError("Quota must be 'General', 'Ladies', or 'Senior Citizen'.")
        return v

    model_config = {"populate_by_name": True}


class ReservationConfirmationDto(BaseModel):
    status: str
    pnr: str
    total_amount_paid: Decimal
    passenger_details: List[PassengerDetailDto]


# ── Cancellation ──────────────────────────────────────────────────────────────

class CancellationRequestDto(BaseModel):
    pnr: str = Field(min_length=11, max_length=11)
    reason: Optional[str] = None


class CancellationConfirmationDto(BaseModel):
    pnr: str
    original_travel_date: datetime
    cancellation_date: datetime
    passenger_name: str
    email: str
    refund_amount: Decimal
