from google.genai import types
from app.agent.tool_registry import execute
from app.core.config import settings
from app.core.exceptions import AgentUnavailable
from app.schemas.chat import ChatResponse


def run_agent(model, ctx, contents, loan_ids):
    used = []
    tickets = []
    for _ in range(settings().max_agent_iterations):
        reply = model.generate(contents, loan_ids)
        parts = reply.parts or []
        calls = [part.function_call for part in parts if part.function_call]
        if not calls:
            answer = "\n".join(part.text for part in parts if part.text and not part.thought).strip()
            if not answer:
                raise AgentUnavailable()
            break
        if len(calls) > 16:
            raise AgentUnavailable()
        contents.append(reply)  # Preserve original ordering, call IDs and opaque signatures.
        observations = []
        for call in calls:
            name = call.name or "unknown"
            result = execute(ctx, name, call.args or {})
            if result["ok"]:
                used.append(name)
                if name == "create_support_ticket":
                    tickets.append(result["data"]["id"])
            observations.append(types.Part(function_response=types.FunctionResponse(
                id=call.id, name=name, response=result)))
        contents.append(types.Content(role="user", parts=observations))
    else:
        answer = "I reached the step limit before completing your request."
    for ticket in dict.fromkeys(tickets):
        if ticket not in answer:
            answer += f" Human support ticket: {ticket}."
    return ChatResponse(conversation_id=ctx.conversation_id, response=answer,
                        tools_used=used, escalated=bool(tickets))
