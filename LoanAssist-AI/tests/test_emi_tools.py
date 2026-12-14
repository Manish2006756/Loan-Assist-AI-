from app.agent.tool_registry import execute


def test_schedule_and_history(ctx):
    schedule = execute(ctx, "get_emi_details", {"loan_id": "LN-101"})["data"]
    payments = execute(ctx, "get_payment_history", {"loan_id": "LN-101"})["data"]
    assert len(schedule) == 24 and len(payments) == 3
    assert payments[0]["payment_date"] == schedule[2]["due_date"]
    assert schedule[2]["amount"] == payments[0]["amount"]
    assert all(x["status"] == "Scheduled" for x in schedule[3:])
