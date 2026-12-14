from google.genai import types
from app.agent.agent_executor import run_agent
from app.agent.memory import load_history
from app.agent.tool_registry import Context
from app.database.models import Conversation, Message, utcnow
from app.database.repositories import owned
from app.services.loan_service import list_loans


def chat(db, customer_id, request, model):
    if request.conversation_id:
        conv = owned(db, Conversation, customer_id, request.conversation_id)
    else:
        conv = Conversation(customer_id=customer_id)
        db.add(conv)
        db.flush()
    contents = load_history(db, customer_id, conv.id)
    contents.append(types.Content(role="user", parts=[types.Part(text=request.message)]))
    loan_ids = [loan.id for loan in list_loans(db, customer_id)]
    result = run_agent(model, Context(db, customer_id, conv.id), contents, loan_ids)
    db.add_all([Message(conversation_id=conv.id, role="user", content=request.message),
                Message(conversation_id=conv.id, role="assistant", content=result.response)])
    conv.updated_at = utcnow()
    db.commit()
    return result
