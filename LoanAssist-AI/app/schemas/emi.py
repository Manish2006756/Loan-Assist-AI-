from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class Instalment(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    loan_id: str
    due_date: date
    amount: Decimal
    status: str


class PaymentDetails(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    loan_id: str
    amount: Decimal
    payment_date: date
    status: str
    reference_id: str
