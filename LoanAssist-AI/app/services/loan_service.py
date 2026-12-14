from app.database.models import Loan
from app.database.repositories import owned, owned_list


def get_loan(db, customer_id, loan_id):
    return owned(db, Loan, customer_id, loan_id)


def list_loans(db, customer_id):
    return owned_list(db, Loan, customer_id)
