import hashlib
import json
from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert
from app.database.models import SupportTicket, identifier, utcnow
from app.database.repositories import owned, owned_list


def create_ticket(db, customer_id, conversation_id, subject, description, category, priority):
    fields = [conversation_id, subject, description, category, priority]
    canonical = json.dumps([" ".join(value.casefold().split()) for value in fields])
    key = hashlib.sha256(canonical.encode()).hexdigest()
    db.execute(insert(SupportTicket).values(id=identifier("tkt"), customer_id=customer_id,
               operation_key=key, subject=subject, description=description, category=category,
               priority=priority, status="open", created_at=utcnow()).on_conflict_do_nothing(
                   index_elements=["customer_id", "operation_key"]))
    return db.scalar(select(SupportTicket).where(SupportTicket.customer_id == customer_id,
                                                SupportTicket.operation_key == key))


def list_tickets(db, customer_id):
    return owned_list(db, SupportTicket, customer_id)


def get_ticket(db, customer_id, ticket_id):
    return owned(db, SupportTicket, customer_id, ticket_id)
