from fastapi import APIRouter
from sqlalchemy import select
from app.api.dependencies import Database, Identity, unauthorized
from app.core.security import issue_token, verify_password
from app.database.models import Customer
from app.schemas.auth import Login, Profile, Token

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/login", response_model=Token)
def login(body: Login, db: Database):
    customer = db.scalar(select(Customer).where(Customer.email == body.email.strip().casefold()))
    if not verify_password(customer.password_hash if customer else None, body.password):
        raise unauthorized()
    return Token(access_token=issue_token(customer.id))


@router.get("/me", response_model=Profile)
def me(customer: Identity):
    return customer
