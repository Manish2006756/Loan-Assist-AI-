from app.core.exceptions import AgentUnavailable


def test_memory_escalation_and_ownership(api, headers, fake, complaint):
    h = headers()
    fake.queue.extend([fake.calls(("create_support_ticket",complaint)), fake.answer("Complaint filed.")])
    first = api.post("/api/chat", headers=h, json={"message":"My document review is delayed. File a complaint."}).json()
    assert first["escalated"]
    ticket = api.get("/api/tickets", headers=h).json()[0]["id"]
    assert ticket in first["response"]
    assert api.get("/api/tickets/" + ticket, headers=h).status_code == 200
    body = {"message":"What was my ticket?", "conversation_id":first["conversation_id"]}
    fake.queue.append(fake.answer(ticket))
    assert api.post("/api/chat", headers=h, json=body).json()["response"] == ticket
    assert ticket in fake.history[-1][-2].parts[0].text
    other = headers("ravi")
    assert api.get("/api/tickets/" + ticket, headers=other).status_code == 404
    assert api.post("/api/chat", headers=other, json=body).status_code == 404


def test_failure_rolls_back(api, headers, fake, complaint):
    h = headers()
    fake.queue.extend([fake.calls(("create_support_ticket",complaint)), AgentUnavailable("sensitive")])
    result = api.post("/api/chat", headers=h, json={"message":"Please report the delayed review."})
    assert result.status_code == 503 and "sensitive" not in result.text
    assert api.get("/api/tickets", headers=h).json() == []


def test_incomplete_complaint(api, headers, fake):
    fake.queue.extend([fake.calls(("create_support_ticket", {})), fake.answer("What happened?")])
    result = api.post("/api/chat", headers=headers(), json={"message":"I have a complaint."}).json()
    assert result["escalated"] is False and result["response"] == "What happened?"
    assert fake.history[1][-1].parts[0].function_response.response["ok"] is False
