"""Serviço de conversa com runtime falso: validação, histórico e resposta de contingência."""
from __future__ import annotations

from pathlib import Path

import pytest

from emporio_agent.application.chat_service import (FALLBACK_REPLY, AgentUnavailableError, ChatService,
                                                    InvalidMessageError)
from emporio_agent.application.ports import AgentReply, ChatTurn
from emporio_agent.infrastructure.sqlite_conversation_store import SqliteConversationStore


class FakeRuntime:
    def __init__(self, fail: bool = False) -> None:
        self.fail = fail
        self.seen_history: list[ChatTurn] = []

    async def reply(self, session_id: str, message: str, history: list[ChatTurn]) -> AgentReply:
        if self.fail:
            raise AgentUnavailableError("fora do ar")
        self.seen_history = history
        return AgentReply(f"eco: {message}", ("get_store_info",))

    async def close(self) -> None:
        return None


@pytest.fixture()
def store(tmp_path: Path) -> SqliteConversationStore:
    return SqliteConversationStore(tmp_path / "chat.db")


async def test_reply_is_stored_and_history_is_passed(store: SqliteConversationStore) -> None:
    runtime = FakeRuntime()
    service = ChatService(runtime, store)
    await service.handle("s1", "oi")
    result = await service.handle("s1", "tudo bem?")
    assert result.reply == "eco: tudo bem?" and result.tools_used == ("get_store_info",)
    assert [t.text for t in runtime.seen_history] == ["oi", "eco: oi"]
    assert [m["role"] for m in service.history("s1")] == ["customer", "assistant", "customer", "assistant"]


async def test_history_survives_a_new_service_instance(tmp_path: Path) -> None:
    await ChatService(FakeRuntime(), SqliteConversationStore(tmp_path / "c.db")).handle("s2", "quero um violão")
    reopened = ChatService(FakeRuntime(), SqliteConversationStore(tmp_path / "c.db"))
    assert reopened.history("s2")[0]["text"] == "quero um violão"


async def test_runtime_failure_returns_fallback(store: SqliteConversationStore) -> None:
    result = await ChatService(FakeRuntime(fail=True), store).handle("s3", "oi")
    assert result.degraded and result.reply == FALLBACK_REPLY


@pytest.mark.parametrize(("session_id", "message"), [("s4", "   "), ("s5", "x" * 2001), ("bad id!", "oi")])
async def test_invalid_input_is_rejected(store: SqliteConversationStore, session_id: str, message: str) -> None:
    with pytest.raises(InvalidMessageError):
        await ChatService(FakeRuntime(), store).handle(session_id, message)
