from google.genai import types
from sqlalchemy import select
from app.core.config import settings
from app.database.models import Conversation, Message
from app.database.repositories import owned


def load_history(db, customer_id, conversation_id):
    conversation = owned(db, Conversation, customer_id, conversation_id)
    messages = list(db.scalars(select(Message).where(Message.conversation_id == conversation.id)
                               .order_by(Message.id.desc()).limit(settings().history_limit)))
    messages.reverse()
    if messages and messages[0].role == "assistant":
        messages.pop(0)
    return [types.Content(role="model" if m.role == "assistant" else "user",
                          parts=[types.Part(text=m.content)]) for m in messages]
