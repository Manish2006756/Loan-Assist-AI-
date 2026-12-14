from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, StringConstraints


class Arguments(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class LoanArgs(Arguments):
    loan_id: Annotated[str, StringConstraints(min_length=1, max_length=80)]


class PolicyArgs(Arguments):
    query: Annotated[str, StringConstraints(min_length=1, max_length=300)]


class TicketArgs(Arguments):
    subject: Annotated[str, StringConstraints(min_length=3, max_length=150)]
    description: Annotated[str, StringConstraints(min_length=10, max_length=2000)]
    category: Literal["application", "payment", "emi", "service", "other"]
    priority: Literal["low", "normal", "high"]
