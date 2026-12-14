from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class LoanStatus(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    status: str


class LoanDetails(LoanStatus):
    loan_type: str
    principal_amount: Decimal
    outstanding_amount: Decimal
    interest_rate: Decimal
    application_date: date
