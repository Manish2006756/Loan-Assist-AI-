from app.schemas.emi import Instalment, PaymentDetails
from app.services.emi_service import instalments, payments
from app.utils.response_formatter import serialize


def get_emi_details(ctx, loan_id):
    """Retrieve the dated instalment schedule for one owned loan in INR."""
    return [serialize(Instalment, row) for row in instalments(ctx.db, ctx.customer_id, loan_id)]


def get_payment_history(ctx, loan_id):
    """Retrieve settled and recorded payments for one owned loan in INR."""
    return [serialize(PaymentDetails, row) for row in payments(ctx.db, ctx.customer_id, loan_id)]
