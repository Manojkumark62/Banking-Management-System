from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from database import get_db
from models.Authentication.otp_verifications import OtpVerification
from models.Authentication.user import User

router = APIRouter(prefix="/dev", tags=["Dev"])


@router.get("/otp")
def get_latest_otp(user_id: int, db: Session = Depends(get_db)):
    """Developer helper: return the latest OTP for a user (development only)."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    otp = (
        db.query(OtpVerification)
        .filter(OtpVerification.user_id == user_id)
        .order_by(OtpVerification.id.desc())
        .first()
    )

    if not otp:
        raise HTTPException(status_code=404, detail="OTP not found")

    return {"otp": otp.otp, "expires_at": otp.expires_at}


@router.get("/auth")
def auth_debug(request: Request, db: Session = Depends(get_db)):
    """Return received auth header, token kind, decoded payloads and current user (dev only)."""
    from utils.jwt_handle import peek_token_type, verify_token

    auth_header = request.headers.get("authorization") or request.headers.get("Authorization")
    token = None
    if auth_header:
        if auth_header.lower().startswith("bearer "):
            token = auth_header[7:].strip()
        elif auth_header.lower().startswith("token "):
            token = auth_header[6:].strip()
        else:
            token = auth_header.strip()

    # fallback to x-access-token
    if not token:
        token = request.headers.get("x-access-token") or request.query_params.get("token")

    token_kind = peek_token_type(token) if token else None
    access_payload = verify_token(token, "access") if token else None
    refresh_payload = verify_token(token, "refresh") if token else None

    user = None
    if access_payload:
        uid = access_payload.get("user_id")
        if uid:
            user_obj = db.query(User).filter(User.id == uid).first()
            if user_obj:
                user = {"id": user_obj.id, "username": user_obj.username, "email": user_obj.email}

    return {
        "auth_header": auth_header,
        "token": token,
        "token_kind": token_kind,
        "access_payload": access_payload,
        "refresh_payload": refresh_payload,
        "user": user,
    }
