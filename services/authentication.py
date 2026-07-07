from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, Request, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from core.config import settings
from models.Authentication.user import User
from models.Authentication.role import Role
from models.Authentication.user_role import UserRole
from models.Authentication.refresh_token import RefreshToken
from models.Authentication.password_reset_tokens import PasswordResetToken
from models.Authentication.otp_verifications import OtpVerification
from schemas.authentication.user import UserCreate

from utils.hashing import hash_password, verify_password
from utils.jwt_handle import create_access_token, create_refresh_token
from utils.otp import generate_otp, get_otp_expiry
from dependencies.audit_log import create_audit_log


class AuthService:

    def __init__(self, db: Session):
        self.db = db

    def register_user(self, request: Request, user: UserCreate):
        try:
            existing_username = self.db.query(User).filter(User.username == user.username).first()
            if existing_username:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

            existing_email = self.db.query(User).filter(User.email == user.email).first()
            if existing_email:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

            default_role = self.db.query(Role).filter(Role.role_name == "CUSTOMER").first()
            if not default_role:
                default_role = Role(role_name="CUSTOMER", description="Customer", status=True)
                self.db.add(default_role)
                self.db.flush()

            new_user = User(
                username=user.username,
                email=user.email,
                password_hash=hash_password(user.password),
                mobile=user.mobile,
                is_active=True,
                is_email_verified=False,
                is_mobile_verified=False,
                is_locked=False,
                failed_login_attempts=0,
            )

            self.db.add(new_user)
            self.db.commit()
            self.db.refresh(new_user)

            user_role = UserRole(user_id=new_user.id, role_id=default_role.id)

            self.db.add(user_role)
            self.db.commit()

            try:
                create_audit_log(
                    db=self.db,
                    request=request,
                    user_id=new_user.id,
                    module="AUTH",
                    action="REGISTER",
                    table_name="users",
                    record_id=new_user.id,
                    old_values=None,
                    new_values=f"User {new_user.username} registered",
                    status="SUCCESS"
                )
            except SQLAlchemyError:
                # audit failures should not block the main flow
                pass

            return {
                "success": True,
                "message": "User registered successfully",
                "user_id": new_user.id
            }
        except SQLAlchemyError as exc:
            try:
                self.db.rollback()
            except Exception:
                pass
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database unavailable") from exc

    def login_user(self, request: Request, username: str, password: str):
        try:
            user = self.db.query(User).filter((User.username == username) | (User.email == username)).first()
        except SQLAlchemyError as exc:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database unavailable") from exc

        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is inactive")

        if not verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

        # Issue access and refresh tokens immediately (MFA bypass)
        access_token = create_access_token({"user_id": user.id, "username": user.username})
        refresh_token = create_refresh_token({"user_id": user.id, "username": user.username})

        refresh = RefreshToken(
            user_id=user.id,
            token=refresh_token,
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            is_revoked=False,
        )

        try:
            self.db.add(refresh)
            self.db.commit()
        except SQLAlchemyError as exc:
            self.db.rollback()
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database unavailable") from exc

        try:
            create_audit_log(
                db=self.db,
                request=request,
                user_id=user.id,
                module="AUTH",
                action="LOGIN",
                table_name="users",
                record_id=user.id,
                old_values=None,
                new_values="User logged in (MFA bypassed)",
                status="SUCCESS"
            )
        except SQLAlchemyError:
            pass

        return {
            "success": True,
            "message": "Login successful.",
            "mfa_required": False,
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
        }

    def refresh_access_token(self, refresh_token: str):

        token = self.db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()

        if not token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        if token.is_revoked:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token revoked")

        user = self.db.query(User).filter(User.id == token.user_id).first()

        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        access_token = create_access_token({"user_id": user.id, "username": user.username})

        return {
            "success": True,
            "access_token": access_token,
            "token_type": "Bearer"
        }

    def logout_user(self, request: Request, refresh_token: str):

        token = self.db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()

        if not token:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Refresh token not found")

        token.is_revoked = True

        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=token.user_id,
            module="AUTH",
            action="LOGOUT",
            table_name="refresh_tokens",
            record_id=token.id,
            old_values=None,
            new_values="User Logout",
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Logout successful"
        }

    def forgot_password(self, request: Request, email: str):

        user = self.db.query(User).filter(User.email == email).first()

        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        reset_token = create_refresh_token({"user_id": user.id, "purpose": "password_reset"})

        password_reset = PasswordResetToken(
            user_id=user.id,
            token=reset_token,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES),
            is_used=False
        )

        self.db.add(password_reset)
        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=user.id,
            module="AUTH",
            action="FORGOT_PASSWORD",
            table_name="password_reset_tokens",
            record_id=password_reset.id,
            old_values=None,
            new_values="Password reset token generated",
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Password reset token generated successfully",
            "reset_token": reset_token
        }

    def reset_password(self, request: Request, token: str, new_password: str):

        reset_token = self.db.query(PasswordResetToken).filter(PasswordResetToken.token == token).first()

        if not reset_token:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid reset token")

        if reset_token.is_used:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reset token already used")

        expires_at = reset_token.expires_at
        if isinstance(expires_at, datetime):
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            if expires_at < datetime.now(timezone.utc):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reset token expired")

        user = self.db.query(User).filter(User.id == reset_token.user_id).first()

        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        user.password_hash = hash_password(new_password)

        reset_token.is_used = True

        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=user.id,
            module="AUTH",
            action="RESET_PASSWORD",
            table_name="users",
            record_id=user.id,
            old_values=None,
            new_values="Password Reset",
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Password reset successfully"
        }

    def send_mfa_otp(self, request: Request, user_id: int):
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        otp_code = generate_otp()
        otp = OtpVerification(
            user_id=user.id,
            otp=otp_code,
            purpose="MFA",
            channel="EMAIL",
            attempts=0,
            expires_at=get_otp_expiry(),
            verified_at=None,
            status=False,
        )

        try:
            self.db.add(otp)
            self.db.commit()
        except SQLAlchemyError as exc:
            self.db.rollback()
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database unavailable") from exc

        return {
            "success": True,
            "message": "MFA OTP sent successfully",
            "user_id": user.id,
            "otp_sent": True,
        }

    def verify_otp(self, request: Request, user_id: int, otp_code: str, purpose: str = "MFA"):
        otp = self.db.query(OtpVerification).filter(
            OtpVerification.user_id == user_id,
            OtpVerification.purpose == purpose,
        ).order_by(OtpVerification.id.desc()).first()

        if not otp:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="OTP not found")

        if otp.status:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP already verified")

        if otp.expires_at.tzinfo is None:
            otp.expires_at = otp.expires_at.replace(tzinfo=timezone.utc)

        if otp.expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP expired")

        if otp.otp != otp_code:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid OTP")

        otp.status = True
        otp.verified_at = datetime.now(timezone.utc)

        user = self.db.query(User).filter(User.id == user_id).first()
        if user:
            user.is_email_verified = True
            user.is_mobile_verified = True

        if purpose == "MFA":
            access_token = create_access_token({"user_id": user.id, "username": user.username})
            refresh_token = create_refresh_token({"user_id": user.id, "username": user.username})

            refresh = RefreshToken(
                user_id=user.id,
                token=refresh_token,
                expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
                is_revoked=False,
            )
            self.db.add(refresh)

        self.db.commit()

        create_audit_log(
            db=self.db,
            request=request,
            user_id=user_id,
            module="AUTH",
            action="OTP_VERIFICATION",
            table_name="otp_verifications",
            record_id=otp.id,
            old_values=None,
            new_values="OTP Verified",
            status="SUCCESS"
        )

        if purpose == "MFA":
            return {
                "success": True,
                "message": "OTP verified successfully",
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "Bearer",
            }

        return {
            "success": True,
            "message": "OTP verified successfully"
        }