from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
    conversation_id: str | None = Field(None, min_length=1, max_length=80)


class ChatResponse(BaseModel):
    conversation_id: str
    response: str
    tools_used: list[str]
    escalated: bool
