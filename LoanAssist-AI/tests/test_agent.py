import os
import httpx
import pytest
from google import genai
from google.genai import types
from app.agent.agent_executor import run_agent
from app.agent.gemini_agent import GeminiAgent
from app.core.config import settings
from app.core.exceptions import AgentUnavailable


def test_multi_round(ctx, fake, complaint):
    parallel = fake.calls(("get_loan_status", {"loan_id":"LN-101"}),
                          ("get_payment_history", {"loan_id":"LN-101"}))
    fake.queue.extend([parallel, fake.calls(("create_support_ticket", complaint)), fake.answer("Filed.")])
    reply = run_agent(fake.model, ctx, [], ["LN-101"])
    assert reply.tools_used == ["get_loan_status","get_payment_history","create_support_ticket"]
    assert reply.escalated and "tkt_" in reply.response
    assert fake.history[1][-2] is parallel
    observations = [p.function_response for p in fake.history[1][-1].parts]
    assert [x.id for x in observations] == ["call-0","call-1"]
    assert observations[0].response["data"]["status"] == "Active"
    assert len(observations[1].response["data"]) == 3


def test_budget(ctx, fake, monkeypatch):
    monkeypatch.setenv("MAX_AGENT_ITERATIONS","1")
    settings.cache_clear()
    fake.queue.append(fake.calls(("get_loan_status", {"loan_id":"LN-101"})))
    assert "step limit" in run_agent(fake.model, ctx, [], ["LN-101"]).response


def test_sdk_network_error(database, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake")
    settings.cache_clear()
    def fail(*args, **kwargs):
        raise httpx.ConnectError("internal")
    from google.genai.models import Models
    monkeypatch.setattr(Models, "generate_content", fail)
    with pytest.raises(AgentUnavailable):
        GeminiAgent().generate([types.Content(role="user",parts=[types.Part(text="Status?")])], [])


@pytest.mark.live
@pytest.mark.skipif(os.getenv("RUN_LIVE_GEMINI") != "1", reason="Requires explicit live opt-in")
def test_live_status(api, headers):
    result = api.post("/api/chat", headers=headers(), json={"message":"Use get_loan_status for LN-101 and report its status."})
    assert result.status_code == 200
    assert "get_loan_status" in result.json()["tools_used"]
    assert "active" in result.json()["response"].lower()
