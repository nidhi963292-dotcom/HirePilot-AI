from __future__ import annotations

import hashlib
import hmac
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.schemas.auth import TokenData

# ---------------------------------------------------------------------------
# Password hashing (with passlib or standard hashlib fallback)
# ---------------------------------------------------------------------------
try:
    from passlib.context import CryptContext

    _pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def hash_password(plain: str) -> str:
        return _pwd_context.hash(plain)

    def verify_password(plain: str, hashed: str) -> bool:
        if hashed.startswith("sha256$"):
            salt = "hirepilot_salt"
            expected = "sha256$" + hashlib.sha256((salt + plain).encode()).hexdigest()
            return hmac.compare_digest(expected, hashed)
        return _pwd_context.verify(plain, hashed)

except ImportError:

    def hash_password(plain: str) -> str:
        salt = "hirepilot_salt"
        return "sha256$" + hashlib.sha256((salt + plain).encode()).hexdigest()

    def verify_password(plain: str, hashed: str) -> bool:
        salt = "hirepilot_salt"
        expected = "sha256$" + hashlib.sha256((salt + plain).encode()).hexdigest()
        return hmac.compare_digest(expected, hashed)


# ---------------------------------------------------------------------------
# JWT (with python-jose or PyJWT fallback)
# ---------------------------------------------------------------------------
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

try:
    from jose import JWTError, jwt
except ImportError:
    import jwt  # PyJWT

    class JWTError(Exception):
        pass


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a signed JWT carrying *data* as claims."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.JWT_EXPIRY_MINUTES)
    )
    to_encode.update({"exp": expire})
    token = jwt.encode(
        to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
    )
    return str(token) if isinstance(token, str) else token.decode("utf-8")


def verify_token(token: str) -> TokenData:
    """Decode and validate a JWT; raise HTTPException on failure."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
        )
        sub: str | None = payload.get("sub")
        user_id: str | None = payload.get("user_id")
        if sub is None or user_id is None:
            raise credentials_exception
        return TokenData(sub=sub, user_id=str(user_id))
    except Exception:
        raise credentials_exception


# ---------------------------------------------------------------------------
# FastAPI dependency
# ---------------------------------------------------------------------------
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
):
    """Return the authenticated User ORM object for the given JWT."""
    from app.models.user import User

    token_data = verify_token(token)
    result = await db.execute(select(User).where(User.email == token_data.sub))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user
