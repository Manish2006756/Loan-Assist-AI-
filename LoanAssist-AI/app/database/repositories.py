from sqlalchemy import select
from app.core.exceptions import UnavailableRecord


def owned(db, model, customer_id, record_id):
    row = db.scalar(select(model).where(model.customer_id == customer_id, model.id == record_id))
    if row is None:
        raise UnavailableRecord()
    return row


def owned_list(db, model, customer_id):
    return db.scalars(select(model).where(model.customer_id == customer_id).order_by(model.id)).all()
