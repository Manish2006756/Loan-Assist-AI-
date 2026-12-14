from app.agent.tool_registry import execute


def test_policy_grounding(ctx):
    search = lambda q: execute(ctx, "search_loan_policy", {"query": q})["data"]
    assert search("What about prepayment?")[0]["id"] == "POL-02"
    assert search("astronomy") == []
