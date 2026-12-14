from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import uuid4
from sqlalchemy import ForeignKey, Integer, String, TypeDecorator, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.database import Base


def utcnow():
    return datetime.now(timezone.utc)


def identifier(prefix):
    return f"{prefix}_{uuid4().hex}"


class FixedPoint(TypeDecorator):
    """Store hundredths as SQLite integers, including fractional percentage rates."""
    impl = Integer
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        scaled = Decimal(str(value)) * 100
        if scaled != scaled.to_integral_value():
            raise ValueError("Expected at most two decimal places")
        return int(scaled)

    def process_result_value(self, value, dialect):
        return None if value is None else Decimal(value).scaleb(-2)


class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    loans: Mapped[list["Loan"]] = relationship(back_populates="customer")
    tickets: Mapped[list["SupportTicket"]] = relationship(back_populates="customer")
    conversations: Mapped[list["Conversation"]] = relationship(back_populates="customer")


class Loan(Base):
    __tablename__ = "loans"
    id: Mapped[str] = mapped_column(primary_key=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    loan_type: Mapped[str]
    principal_amount: Mapped[Decimal] = mapped_column(FixedPoint())
    outstanding_amount: Mapped[Decimal] = mapped_column(FixedPoint())
    interest_rate: Mapped[Decimal] = mapped_column(FixedPoint())
    application_date: Mapped[date]
    status: Mapped[str]
    customer: Mapped[Customer] = relationship(back_populates="loans")
    emis: Mapped[list["EMI"]] = relationship(back_populates="loan")
    payments: Mapped[list["Payment"]] = relationship(back_populates="loan")


class EMI(Base):
    __tablename__ = "emis"
    id: Mapped[str] = mapped_column(primary_key=True)
    loan_id: Mapped[str] = mapped_column(ForeignKey("loans.id"), index=True)
    due_date: Mapped[date]
    amount: Mapped[Decimal] = mapped_column(FixedPoint())
    status: Mapped[str]
    loan: Mapped[Loan] = relationship(back_populates="emis")


class Payment(Base):
    __tablename__ = "payments"
    id: Mapped[str] = mapped_column(primary_key=True)
    loan_id: Mapped[str] = mapped_column(ForeignKey("loans.id"), index=True)
    amount: Mapped[Decimal] = mapped_column(FixedPoint())
    payment_date: Mapped[date]
    status: Mapped[str]
    reference_id: Mapped[str] = mapped_column(unique=True)
    loan: Mapped[Loan] = relationship(back_populates="payments")


class SupportTicket(Base):
    __tablename__ = "support_tickets"
    __table_args__ = (UniqueConstraint("customer_id", "operation_key"),)
    id: Mapped[str] = mapped_column(primary_key=True, default=lambda: identifier("tkt"))
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    operation_key: Mapped[str]
    subject: Mapped[str]
    description: Mapped[str]
    category: Mapped[str]
    priority: Mapped[str]
    status: Mapped[str] = mapped_column(default="open")
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    customer: Mapped[Customer] = relationship(back_populates="tickets")


class Conversation(Base):
    __tablename__ = "conversations"
    id: Mapped[str] = mapped_column(primary_key=True, default=lambda: identifier("conv"))
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)
    customer: Mapped[Customer] = relationship(back_populates="conversations")
    messages: Mapped[list["Message"]] = relationship(back_populates="conversation")
    executions: Mapped[list["ToolExecution"]] = relationship(back_populates="conversation")


class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), index=True)
    role: Mapped[str]
    content: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    conversation: Mapped[Conversation] = relationship(back_populates="messages")


class ToolExecution(Base):
    __tablename__ = "tool_executions"
    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), index=True)
    tool_name: Mapped[str] = mapped_column(String(80))
    status: Mapped[str]
    duration_ms: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    conversation: Mapped[Conversation] = relationship(back_populates="executions")
