from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from database import get_db
from models.Authentication.user import User
from utils.jwt_handle import verify_token, peek_token_type

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(request: Request, token: str | None = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    token_value = token

    if not token_value:
        auth_header = request.headers.get("authorization") or request.headers.get("Authorization")
        if auth_header:
            if auth_header.lower().startswith("bearer "):
                token_value = auth_header[7:].strip()
            elif auth_header.lower().startswith("token "):
                token_value = auth_header[6:].strip()
            else:
                token_value = auth_header.strip()

    if not token_value:
        token_value = request.headers.get("x-access-token") or request.headers.get("X-Access-Token")

    if not token_value:
        token_value = request.query_params.get("token") or request.query_params.get("access_token")

    if not token_value:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in and complete MFA to get an access token.",
        )

    normalized_token = token_value.strip()
    if normalized_token.lower().startswith("bearer "):
        normalized_token = normalized_token[7:].strip()
    elif normalized_token.lower().startswith("token "):
        normalized_token = normalized_token[6:].strip()

    payload = verify_token(normalized_token, "access")
    if not payload:
        # try to provide a clearer message when a refresh token is accidentally used
        token_kind = peek_token_type(normalized_token)
        if token_kind == "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Received a refresh token. Use the access token (from MFA verification) in the Authorization header.",
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token. Please log in again and complete MFA.",
        )

    user = db.query(User).filter(User.id == payload.get("user_id")).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is inactive")
    return current_user


def get_current_verified_user(current_user: User = Depends(get_current_active_user)) -> User:
    if not current_user.is_email_verified and not current_user.is_mobile_verified:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is not verified")
    return current_user