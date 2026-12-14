from app.schemas.ticket import TicketDetails
from app.services.ticket_service import create_ticket
from app.utils.response_formatter import serialize


def create_support_ticket(ctx, **fields):
    """Queue a documented complaint for human review and return its ticket ID."""
    ticket = create_ticket(ctx.db, ctx.customer_id, ctx.conversation_id, **fields)
    return serialize(TicketDetails, ticket)
