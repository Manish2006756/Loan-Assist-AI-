from typing import Annotated
from fastapi import APIRouter, Depends
from app.api.dependencies import Database, Identity
from app.agent.gemini_agent import GeminiAgent
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.conversation_service import chat

router = APIRouter(prefix="/api", tags=["Agent"])


@router.post("/chat", response_model=ChatResponse)
def send(body: ChatRequest, db: Database, customer: Identity, model: Annotated[GeminiAgent, Depends(GeminiAgent)]):
    return chat(db, customer.id, body, model)
