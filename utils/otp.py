import random
from datetime import datetime, timedelta, timezone
from core.config import settings


def generate_otp() -> str:
    return "".join(random.choices("0123456789", k=settings.OTP_LENGTH))


def get_otp_expiry() -> datetime:
    return datetime.now(timezone.utc) + timedelta(minutes=settings.OTP_EXPIRE_MINUTES)


def verify_otp(stored_otp: str, entered_otp: str, expires_at: datetime) -> bool:
    return stored_otp == entered_otp and datetime.now(timezone.utc) <= expires_at