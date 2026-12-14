# LoanAssist AI

LoanAssist is a FastAPI support agent for a fictional INR loan portfolio. A signed-in customer can ask about a loan, check instalments and payments, search policy passages, and file a complaint for human review. Gemini chooses among six native functions. The application executes each requested function against a customer-scoped service and sends its observed result back to the model.

## Architecture

```text
Customer → FastAPI → JWT identity → conversation history → Gemini
                       ↑                                  │ function calls
                       │                                  ↓
                       └─ scoped service ← validated tool registry
                               │
                          SQLite / policy file
                               │
                 function responses → Gemini → next call or answer
```

The agent sends all calls from a model response back as one ordered batch of observations. It retains the original model parts and their signatures during the turn. A later HTTP request rebuilds the recent user/assistant dialogue from SQLite. Only loan references belonging to the signed-in customer enter the model's initial context. The model must call a tool for current account facts.

A successful ticket operation places the complaint in the local human-review queue. The API reports `escalated: true` and includes the actual receipt. Matching ticket fields within the same conversation reuse the receipt. A turn commits its messages, audit records and tickets together. A provider or database failure rolls the turn back. Hitting the step limit returns a partial-completion message and any successful ticket receipts.

## Stack and source layout

Python 3.11+, FastAPI, Uvicorn, google-genai, SQLAlchemy 2, SQLite, Pydantic v2, Pydantic Settings, Argon2id, PyJWT and Pytest.

| Location | Responsibility |
| --- | --- |
| `app/main.py`, `app/api/` | HTTP endpoints, bearer identity, error mapping and OpenAPI |
| `app/agent/` | Gemini adapter, prompt, memory, function declarations, validation and execution loop |
| `app/tools/` | Six model-callable operations and serialization |
| `app/services/` | Loan, EMI, policy, ticket and conversation workflows |
| `app/database/` | Engine, eight related tables, scoped lookups and repeatable fixtures |
| `app/schemas/`, `app/core/`, `app/utils/` | API models, settings, password/JWT handling, logging and formatting |
| `data/policies.json` | Searchable fictional policies |
| `scripts/init_db.py`, `tests/` | Database setup, isolated tests and optional live Gemini test |

## Installation and environment

From the `LoanAssist-AI` directory, create a virtual environment and activate it.

```bash
python -m venv .venv
# Linux or macOS
source .venv/bin/activate
# Windows PowerShell
# .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy `.env.example` to `.env` (PowerShell: `Copy-Item .env.example .env`; Linux/macOS: `cp .env.example .env`). Generate a signing secret with `python -c "import secrets; print(secrets.token_urlsafe(48))"` and put it in `SECRET_KEY`. Set `GEMINI_API_KEY` to your Gemini API credential for live chat. The regular test suite supplies its own settings.

| Variable | Purpose |
| --- | --- |
| GEMINI_MODEL | Model ID or supported alias with native function calling. Example uses the Flash latest alias. |
| DATABASE_URL | SQLite database, relative to the launch directory by default |
| ACCESS_TOKEN_EXPIRE_MINUTES | Bearer token lifetime |
| MAX_AGENT_ITERATIONS | Maximum Gemini responses requested per turn |
| HISTORY_LIMIT | Maximum prior dialogue messages loaded per conversation |
| DEBUG | Application logger verbosity |

## Initialize and run

```bash
python scripts/init_db.py
uvicorn app.main:app --reload
```
## Run LoanAssist-AI Locally

### Start the Backend

```powershell
cd C:\Users\manish\Downloads\LoanAssist-AI\LoanAssist-AI

..\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### Open Application

http://127.0.0.1:8000/


Open [Swagger UI](http://127.0.0.1:8000/docs). Run the login endpoint, copy the returned access token, choose **Authorize**, and paste the token value. The seeded records represent a fixed demonstration snapshot. The initializer can run again on the same database.

| Demo email | Password | Loan |
| --- | --- | --- |
| asha@example.test | SyntheticDemo!42 | LN-101 |
| ravi@example.test | SyntheticDemo!42 | LN-102 |
| mira@example.test | SyntheticDemo!42 | LN-103 |

## HTTP API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /health | Process health |
| POST | /api/auth/login | Exchange email and password for a bearer token |
| GET | /api/auth/me | Current profile |
| POST | /api/chat | Start or continue a conversation |
| GET | /api/loans | Customer loan list |
| GET | /api/loans/{loan_id} | Loan details, principal, outstanding amount and rate |
| GET | /api/loans/{loan_id}/emi | Instalment schedule |
| GET | /api/loans/{loan_id}/payments | Payment history, newest first |
| GET | /api/tickets | Customer ticket queue |
| GET | /api/tickets/{ticket_id} | One ticket |

All customer routes require `Authorization: Bearer <token>`. Login accepts `{"email":"asha@example.test","password":"SyntheticDemo!42"}`. Monetary amounts serialize as decimal strings. Missing and foreign records return the same 404. Invalid input returns 422. A provider or storage outage returns 503 with a sanitized detail message.

## Example conversations

Send this body to `POST /api/chat`:

```json
{"message":"Check my loan status and file a complaint because the document review is delayed.","conversation_id":null}
```

A typical trace is `get_loan_status → create_support_ticket → final response`. The response contains the conversation ID, answer, successful tool names and escalation flag. Check the ticket receipt using the tickets endpoint. Actual wording, IDs and tool order depend on the model.

- Continue with “Which ticket did you create?” and include the returned conversation ID.
- Ask “Show my next scheduled EMI and my latest payment.” The agent can combine the instalment schedule and payment history.
- Ask “What is the policy for early repayment?” Policy results include the fictional passage and its ID.
- For “I have a complaint,” the agent should ask for the issue before opening a ticket.

## Testing

```bash
python -m pytest -q
```

Ordinary tests use temporary SQLite databases, real JWTs and mocked Gemini responses. They exercise parallel calls, successive rounds, function responses, ownership, tool errors, memory, ticket deduplication, rollback and provider errors.

To explicitly exercise the configured Gemini model, set `RUN_LIVE_GEMINI=1` in the shell and run `python -m pytest -m live -q` with a valid API key. This sends synthetic demo content to Google and can consume API quota.

## Security and deployment limits

Use only synthetic data. The model receives customer messages, recent conversation history and requested tool results. JWT identity supplies the customer scope inside the host. The registry rejects extra tool arguments. Passwords use Argon2id, and the audit table records the tool name, outcome and duration. SQLite stores money and rates as scaled integers.

The local queue needs a human operator or a downstream integration. This demo uses shared published demo passwords, local unencrypted storage and short-lived bearer tokens. It has no staff console, token revocation or rate limiting. The system prompt guides language and escalation; authorization and validation run in Python. SQLite serializes writes, and a multi-round turn can hold a write transaction during model calls. Use the local setup for sequential demos.

## Future enhancements

Add staff queue processing, durable request-level idempotency, per-conversation concurrency control, and database migrations before deploying to multiple workers. Add monitoring and evaluations for tool selection and unsupported claims when changing models.
