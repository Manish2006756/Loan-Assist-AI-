from fastapi import APIRouter
from app.api.dependencies import Database, Identity
from app.schemas.ticket import TicketDetails
from app.services.ticket_service import list_tickets, get_ticket

router = APIRouter(prefix="/api/tickets", tags=["Support"])


@router.get("", response_model=list[TicketDetails])
def tickets(db: Database, customer: Identity):
    return list_tickets(db, customer.id)


@router.get("/{ticket_id}", response_model=TicketDetails)
def ticket(ticket_id: str, db: Database, customer: Identity):
    return get_ticket(db, customer.id, ticket_id)
