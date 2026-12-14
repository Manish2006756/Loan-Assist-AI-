"""Exercise the installed SDK's wire format without contacting Google."""
import json
import httpx
from app.core.config import settings


def test_native_function_exchange(api, headers, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "synthetic-test-key")
    settings.cache_clear()
    requests = []

    def provider(client, request, **kwargs):
        body = json.loads(request.content)
        requests.append(body)
        if len(requests) == 1:
            parts = [{"functionCall": {"name": "get_loan_status", "args": {"loan_id": "LN-101"},
                                       "id": "status-1"}, "thoughtSignature": "c2ln"}]
        else:
            parts = [{"text": "Your loan status is Active."}]
        return httpx.Response(200, request=request, json={"candidates": [
            {"content": {"role": "model", "parts": parts}, "finishReason": "STOP"}]})

    monkeypatch.setattr(httpx.Client, "send", provider)
    # Starlette's test transport uses httpx.Client.send too. Invoke the service directly
    # so only requests emitted by google-genai encounter the simulated provider.
    from sqlalchemy.orm import Session
    from app.database.database import engine
    from app.services.conversation_service import chat
    from app.schemas.chat import ChatRequest
    from app.agent.gemini_agent import GeminiAgent
    with Session(engine()) as db:
        result = chat(db, "C-001", ChatRequest(message="What is my loan status?"), GeminiAgent())
    assert result.tools_used == ["get_loan_status"]
    assert result.response == "Your loan status is Active."
    assert len(requests[0]["tools"][0]["functionDeclarations"]) == 6
    assert requests[1]["contents"][-2]["parts"][0]["thoughtSignature"] == "c2ln"
    observation = requests[1]["contents"][-1]["parts"][0]["functionResponse"]
    assert observation["id"] == "status-1"
    assert observation["response"]["data"]["status"] == "Active"
