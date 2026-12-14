import os
from types import SimpleNamespace
import pytest
from fastapi.testclient import TestClient
from google.genai import types
from sqlalchemy.orm import Session
from app.agent.gemini_agent import GeminiAgent
from app.agent.tool_registry import Context
from app.core.config import settings
from app.database.database import Base, engine
from app.database.models import Conversation
from app.database.seed import seed
from app.main import app


@pytest.fixture
def database(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///" + (tmp_path / "test.db").as_posix())
    monkeypatch.setenv("SECRET_KEY", "isolated-pytest-secret-key-for-synthetic-tests")
    settings.cache_clear()
    engine.cache_clear()
    Base.metadata.create_all(engine())
    with Session(engine()) as db:
        seed(db)
    yield
    engine().dispose()
    engine.cache_clear()
    settings.cache_clear()


@pytest.fixture
def ctx(database):
    with Session(engine()) as db:
        conv = Conversation(customer_id="C-001")
        db.add(conv)
        db.flush()
        yield Context(db, conv.customer_id, conv.id)


@pytest.fixture
def api(database):
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def headers(api):
    def login(name="asha"):
        reply = api.post("/api/auth/login", json={"email": name + "@example.test", "password": "SyntheticDemo!42"})
        assert reply.status_code == 200
        return {"Authorization": "Bearer " + reply.json()["access_token"]}
    return login


def answer(text):
    return types.Content(role="model", parts=[types.Part(text=text)])


def calls(*items):
    return types.Content(role="model", parts=[types.Part(thought_signature=b"opaque",
        function_call=types.FunctionCall(name=name, args=args, id=f"call-{i}"))
        for i, (name, args) in enumerate(items)])


@pytest.fixture
def fake():
    queue, history = [], []

    def generate(contents, loan_ids):
        history.append(list(contents))
        next_item = queue.pop(0)
        if isinstance(next_item, Exception):
            raise next_item
        return next_item
    model = SimpleNamespace(generate=generate)
    app.dependency_overrides[GeminiAgent] = lambda: model
    yield SimpleNamespace(queue=queue, history=history, model=model, calls=calls, answer=answer)
    app.dependency_overrides.pop(GeminiAgent, None)


@pytest.fixture
def complaint():
    return dict(subject="Delayed review", description="My submitted documents are still under review.",
                category="application", priority="normal")
