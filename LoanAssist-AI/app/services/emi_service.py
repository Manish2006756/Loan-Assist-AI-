from sqlalchemy import select
from app.database.models import EMI, Payment
from app.services.loan_service import get_loan


def instalments(db, customer_id, loan_id):
    loan = get_loan(db, customer_id, loan_id)
    return db.scalars(select(EMI).where(EMI.loan_id == loan.id).order_by(EMI.due_date)).all()


def payments(db, customer_id, loan_id):
    loan = get_loan(db, customer_id, loan_id)
    return db.scalars(select(Payment).where(Payment.loan_id == loan.id)
                      .order_by(Payment.payment_date.desc())).all()
