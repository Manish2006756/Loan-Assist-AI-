from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException
from app.api.routes import auth, chat, loans, tickets
from app.core.config import settings
from app.core.exceptions import AgentUnavailable, UnavailableRecord
from app.core.logging_config import configure_logging


@asynccontextmanager
async def lifespan(app):
    configure_logging(settings().debug)
    yield


app = FastAPI(title="LoanAssist AI", version="1.0", lifespan=lifespan)
web = Path(__file__).parent / "web"
app.mount("/assets", StaticFiles(directory=web), name="assets")


@app.get("/", include_in_schema=False)
def customer_portal():
    return FileResponse(web / "index.html")


for router in (auth.router, chat.router, loans.router, tickets.router):
    app.include_router(router)


class Health(BaseModel):
    status: Literal["ok"] = "ok"


@app.get("/health", response_model=Health)
def health():
    return Health()


def failure(status, message, headers=None):
    return JSONResponse({"detail": message}, status_code=status, headers=headers)


@app.exception_handler(UnavailableRecord)
async def missing(request, exc):
    return failure(404, "Record unavailable")


@app.exception_handler(AgentUnavailable)
async def model_failure(request, exc):
    return failure(503, "Agent unavailable. Please retry your request.")


@app.exception_handler(SQLAlchemyError)
async def db_failure(request, exc):
    return failure(503, "Storage unavailable. Please retry your request.")


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return failure(422, "Invalid request fields")


@app.exception_handler(HTTPException)
async def http_error(request, exc):
    return failure(exc.status_code, exc.detail, exc.headers)


@app.exception_handler(Exception)
async def unexpected(request, exc):
    return failure(500, "Request could not be completed")
