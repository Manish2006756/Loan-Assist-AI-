from datetime import datetime, timedelta, timezone
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from app.core.config import settings

hasher = PasswordHasher()
_dummy = hasher.hash("unusable synthetic fallback")


def verify_password(encoded, password):
    try:
        return hasher.verify(encoded or _dummy, password) and bool(encoded)
    except (VerificationError, InvalidHashError):
        return False


def issue_token(customer_id):
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": customer_id, "iat": now, "iss": "loanassist",
                       "exp": now + timedelta(minutes=settings().access_token_expire_minutes)},
                      settings().secret_key.get_secret_value(), algorithm="HS256")


def token_subject(token):
    claims = jwt.decode(token, settings().secret_key.get_secret_value(), algorithms=["HS256"],
                        issuer="loanassist", options={"require": ["exp", "iat", "sub"]})
    return claims["sub"]
