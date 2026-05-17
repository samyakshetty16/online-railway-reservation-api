from fastapi import APIRouter, Depends, HTTPException, status
from app.dependencies import get_auth_service, get_user_repo, get_email_service
from app.models.models import User
from app.schemas.schemas import UserRegisterDto, LoginDto, TokenResponseDto
from app.services.auth_service import AuthService
from app.services.email_service import EmailService
from app.repositories.user_repository import UserRepository

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/register", status_code=status.HTTP_200_OK)
async def register(
    dto: UserRegisterDto,
    user_repo: UserRepository = Depends(get_user_repo),
    auth_service: AuthService = Depends(get_auth_service),
    email_service: EmailService = Depends(get_email_service),
):
    if user_repo.exists(dto.username):
        raise HTTPException(status_code=400, detail="Username already exists.")

    user = User(
        username=dto.username,
        email=dto.email,
        password_hash=AuthService.hash_password(dto.password),
        role="Passenger",
    )
    user_repo.add(user)

    subject = "Welcome to Online Railway Reservation"
    body = f"Hello {dto.username},\n\nYour account has been successfully created!"
    await email_service.send_confirmation_email(dto.email, subject, body)

    return {"message": "Registration successful. A confirmation email has been sent."}


@router.post("/login", response_model=TokenResponseDto)
def login(
    dto: LoginDto,
    auth_service: AuthService = Depends(get_auth_service),
):
    user = auth_service.authenticate(dto.username, dto.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials.")

    token = AuthService.create_token(user)
    return TokenResponseDto(token=token, username=user.username, role=user.role)
