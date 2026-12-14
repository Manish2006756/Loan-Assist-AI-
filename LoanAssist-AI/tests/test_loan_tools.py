from app.agent.tool_registry import execute
from app.database.seed import seed


def test_owned_loan(ctx):
    seed(ctx.db)
    data = execute(ctx, "get_loan_details", {"loan_id": "LN-101"})["data"]
    assert data["principal_amount"] == "500000.00"
    assert data["status"] == "Active"
    assert not execute(ctx, "get_loan_status", {"loan_id": "LN-102"})["ok"]


def test_loan_api(api, headers):
    h = headers()
    assert [x["id"] for x in api.get("/api/loans", headers=h).json()] == ["LN-101"]
    assert api.get("/api/loans/LN-101", headers=h).status_code == 200
