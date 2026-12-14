from app.agent.tool_registry import execute
from app.services.ticket_service import list_tickets


def test_duplicate_and_invalid(ctx, complaint):
    one = execute(ctx, "create_support_ticket", complaint)
    two = execute(ctx, "create_support_ticket", complaint)
    assert one["data"]["id"] == two["data"]["id"]
    assert not execute(ctx, "create_support_ticket", {**complaint, "description": " "})["ok"]
    assert len(list_tickets(ctx.db, ctx.customer_id)) == 1
