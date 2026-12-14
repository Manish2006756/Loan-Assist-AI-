from app.schemas.loan import LoanStatus, LoanDetails
from app.services.loan_service import get_loan
from app.utils.response_formatter import serialize


def get_loan_status(ctx, loan_id):
    """Retrieve the application or servicing status for one owned loan."""
    return serialize(LoanStatus, get_loan(ctx.db, ctx.customer_id, loan_id))


def get_loan_details(ctx, loan_id):
    """Retrieve an owned loan's principal, outstanding INR balance, rate and status."""
    return serialize(LoanDetails, get_loan(ctx.db, ctx.customer_id, loan_id))
