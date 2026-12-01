"""Portas da aplicação. A infraestrutura implementa; a aplicação só conhece estas interfaces."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol

from emporio_agent.domain.models import Category, Customer, Order, Product, Promotion


class CatalogRepository(Protocol):
    def categories(self) -> list[Category]: ...
    def products(self) -> list[Product]: ...
    def product_by_id(self, product_id: int) -> Product | None: ...
    def active_promotion(self, product_id: int) -> Promotion | None: ...
    def order_by_id(self, order_id: int) -> Order | None: ...
    def customer_by_id(self, customer_id: int) -> Customer | None: ...
    def orders_by_customer(self, customer_id: int) -> list[Order]: ...
    def find_customer(self, email_or_phone: str) -> Customer | None: ...


@dataclass(frozen=True)
class PolicySection:
    section_id: str
    title: str
    text: str
    score: float = 0.0


class PolicyRetriever(Protocol):
    def search(self, query: str, limit: int = 3) -> list[PolicySection]: ...


@dataclass(frozen=True)
class ChatTurn:
    role: str  # "customer" | "assistant"
    text: str
    created_at: str


class ConversationStore(Protocol):
    def append(self, session_id: str, role: str, text: str) -> None: ...
    def history(self, session_id: str, limit: int = 20) -> list[ChatTurn]: ...


@dataclass(frozen=True)
class HandoffRequest:
    session_id: str
    reason: str
    summary: str
    customer_contact: str | None = None


class HandoffQueue(Protocol):
    def register(self, request: HandoffRequest) -> str: ...


class Clock(Protocol):
    def now(self) -> datetime: ...


@dataclass(frozen=True)
class ToolOutput:
    """Uma chamada de ferramenta do turno: nome, argumentos que o modelo passou e o resultado devolvido."""
    name: str
    arguments: dict
    result: dict


@dataclass(frozen=True)
class AgentReply:
    text: str
    tools_used: tuple[str, ...] = field(default_factory=tuple)
    tool_outputs: tuple[ToolOutput, ...] = field(default_factory=tuple)


class ProductPhotoResolver(Protocol):
    def photo_for(self, name: str, category: str) -> dict | None: ...


class AgentRuntime(Protocol):
    async def reply(self, session_id: str, message: str, history: list[ChatTurn]) -> AgentReply: ...
    async def close(self) -> None: ...
