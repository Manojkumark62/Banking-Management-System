from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import get_db
from schemas.authentication.user import UserCreate
from services.authentication import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


class OAuth2PasswordRequestFormOnly(OAuth2PasswordRequestForm):
    def __init__(self, username: Annotated[str, Form(...)], password: Annotated[str, Form(...)]):
        self.username = username
        self.password = password
        self.scopes = []
        self.client_id = None
        self.client_secret = None


@router.post("/register")
def register(request: Request, user: UserCreate, db: Session = Depends(get_db)):
    return AuthService(db).register_user(request, user)


@router.post("/login")
def login(
    request: Request,
    db: Session = Depends(get_db),
    form_data: Annotated[OAuth2PasswordRequestFormOnly, Depends()] = None,
):
    username = form_data.username if form_data else None
    password = form_data.password if form_data else None

    if not username or not password:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Username and password are required")

    return AuthService(db).login_user(request, username, password)


@router.post("/refresh-token")
def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    return AuthService(db).refresh_access_token(refresh_token)


@router.post("/logout")
def logout(request: Request, refresh_token: str, db: Session = Depends(get_db)):
    return AuthService(db).logout_user(request, refresh_token)


@router.post("/forgot-password")
def forgot_password(request: Request, email: str, db: Session = Depends(get_db)):
    return AuthService(db).forgot_password(request, email)


@router.post("/reset-password")
def reset_password(request: Request, token: str, new_password: str, db: Session = Depends(get_db)):
    return AuthService(db).reset_password(request, token, new_password)


@router.post("/mfa/send-otp")
def send_mfa_otp(request: Request, user_id: int, db: Session = Depends(get_db)):
    return AuthService(db).send_mfa_otp(request, user_id)


@router.post("/mfa/verify")
def verify_mfa(request: Request, user_id: int, otp_code: str, db: Session = Depends(get_db)):
    return AuthService(db).verify_otp(request, user_id, otp_code, purpose="MFA")
