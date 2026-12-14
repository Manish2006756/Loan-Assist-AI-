from fastapi import APIRouter
from app.api.dependencies import Database, Identity
from app.schemas.loan import LoanDetails
from app.schemas.emi import Instalment, PaymentDetails
from app.services.loan_service import list_loans, get_loan
from app.services.emi_service import instalments, payments

router = APIRouter(prefix="/api/loans", tags=["Loans"])


@router.get("", response_model=list[LoanDetails])
def loans(db: Database, customer: Identity):
    return list_loans(db, customer.id)


@router.get("/{loan_id}", response_model=LoanDetails)
def details(loan_id: str, db: Database, customer: Identity):
    return get_loan(db, customer.id, loan_id)


@router.get("/{loan_id}/emi", response_model=list[Instalment])
def emi(loan_id: str, db: Database, customer: Identity):
    return instalments(db, customer.id, loan_id)


@router.get("/{loan_id}/payments", response_model=list[PaymentDetails])
def history(loan_id: str, db: Database, customer: Identity):
    return payments(db, customer.id, loan_id)
