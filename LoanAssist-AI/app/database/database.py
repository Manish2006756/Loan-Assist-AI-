from functools import lru_cache
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session
from app.core.config import settings


class Base(DeclarativeBase):
    pass


@lru_cache
def engine():
    db = create_engine(settings().database_url, connect_args={"check_same_thread": False, "timeout": 15})

    @event.listens_for(db, "connect")
    def configure(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    return db


def get_db():
    with Session(engine(), expire_on_commit=False) as db:
        yield db
