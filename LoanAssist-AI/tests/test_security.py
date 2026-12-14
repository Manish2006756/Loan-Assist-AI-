import pytest
from app.agent.tool_registry import execute


@pytest.mark.parametrize("suffix", ["", "/emi", "/payments"])
def test_foreign_loan(api, headers, suffix):
    path = "/api/loans/LN-102" + suffix
    assert api.get(path).status_code == 401
    assert api.get(path, headers=headers()).status_code == 404


def test_token_and_identity_injection(api, ctx):
    assert api.get("/api/auth/me", headers={"Authorization":"Bearer forged"}).status_code == 401
    assert not execute(ctx, "get_loan_details", {"customer_id":"C-002", "loan_id":"LN-102"})["ok"]
    assert not execute(ctx, "arbitrary_command", {})["ok"]
