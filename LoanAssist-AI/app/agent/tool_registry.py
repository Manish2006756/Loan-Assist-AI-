import logging
from dataclasses import dataclass
from time import monotonic
from google.genai import types
from pydantic import ValidationError
from sqlalchemy.orm import Session
from app.agent.tool_schemas import LoanArgs, PolicyArgs, TicketArgs
from app.core.exceptions import UnavailableRecord
from app.database.models import ToolExecution
from app.tools.loan_tools import get_loan_status, get_loan_details
from app.tools.emi_tools import get_emi_details, get_payment_history
from app.tools.policy_tools import search_loan_policy
from app.tools.support_tools import create_support_ticket

TOOLS = {fn.__name__: (fn, schema) for fn, schema in (
    (get_loan_status, LoanArgs), (get_loan_details, LoanArgs), (get_emi_details, LoanArgs),
    (get_payment_history, LoanArgs), (search_loan_policy, PolicyArgs), (create_support_ticket, TicketArgs)
)}
logger = logging.getLogger("loanassist.tools")


@dataclass(frozen=True)
class Context:
    db: Session
    customer_id: str
    conversation_id: str


def declarations():
    result = []
    for name, (handler, schema) in TOOLS.items():
        params = schema.model_json_schema()
        params.pop("additionalProperties", None)
        result.append(types.FunctionDeclaration(name=name, description=handler.__doc__,
                                               parameters_json_schema=params))
    return result


def execute(ctx, name, args):
    started = monotonic()
    status = "unknown_tool"
    result = {"ok": False, "error": "Unknown tool"}
    if name in TOOLS:
        handler, schema = TOOLS[name]
        try:
            fields = schema.model_validate(args)
            result = {"ok": True, "data": handler(ctx, **fields.model_dump())}
            status = "success"
        except ValidationError:
            status = "invalid_arguments"
            result = {"ok": False, "error": "Invalid or missing arguments. Check required fields."}
        except UnavailableRecord:
            status = "unavailable"
            result = {"ok": False, "error": "Record unavailable"}
    duration = round((monotonic() - started) * 1000)
    safe_name = name if name in TOOLS else "unknown"
    ctx.db.add(ToolExecution(conversation_id=ctx.conversation_id, tool_name=safe_name,
                             status=status, duration_ms=duration))
    logger.info("tool=%s status=%s duration_ms=%d", safe_name, status, duration)
    return result
