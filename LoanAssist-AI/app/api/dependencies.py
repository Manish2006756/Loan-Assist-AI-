from typing import Annotated
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.core.security import token_subject
from app.database.database import get_db
from app.database.models import Customer

Database = Annotated[Session, Depends(get_db)]
bearer = HTTPBearer(auto_error=False)


def unauthorized():
    return HTTPException(401, "Invalid credentials", headers={"WWW-Authenticate": "Bearer"})


def current_customer(db: Database, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
    if not credentials:
        raise unauthorized()
    try:
        customer = db.get(Customer, token_subject(credentials.credentials))
    except jwt.InvalidTokenError:
        raise unauthorized() from None
    if customer is None:
        raise unauthorized()
    return customer


Identity = Annotated[Customer, Depends(current_customer)]
