"""Borda HTTP com serviço falso, e validação da configuração vinda do ambiente."""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from emporio_agent.api.container import Settings
from emporio_agent.api.http_server import create_app
from emporio_agent.application.chat_service import ChatService
from emporio_agent.application.ports import AgentReply, ChatTurn
from emporio_agent.infrastructure.sqlite_conversation_store import SqliteConversationStore


class EchoRuntime:
    async def reply(self, session_id: str, message: str, history: list[ChatTurn]) -> AgentReply:
        return AgentReply(f"eco: {message}", ("search_products",))

    async def close(self) -> None:
        return None


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    service = ChatService(EchoRuntime(), SqliteConversationStore(tmp_path / "c.db"))
    with TestClient(create_app(service)) as test_client:
        yield test_client


def test_chat_round_trip_and_history(client: TestClient) -> None:
    response = client.post("/api/chat", json={"session_id": "web-1", "message": "oi"})
    assert response.status_code == 200 and response.json() == {
        "reply": "eco: oi", "tools_used": ["search_products"], "degraded": False, "cards": []}
    assert len(client.get("/api/history/web-1").json()["messages"]) == 2


@pytest.mark.parametrize("body", [{"session_id": "x", "message": ""}, {"session_id": "a b", "message": "oi"},
                                  {"message": "oi"}])
def test_invalid_requests_are_422(client: TestClient, body: dict) -> None:
    assert client.post("/api/chat", json=body).status_code == 422


def test_settings_validate_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("STORE_REFERENCE_DATE", "2026-03-25")
    monkeypatch.setenv("EMPORIO_EFFORT", "medium")
    settings = Settings.from_env()
    assert str(settings.reference_date) == "2026-03-25" and settings.effort == "medium"
    monkeypatch.setenv("EMPORIO_DATA_DIR", str(tmp_path))
    with pytest.raises(ValidationError):
        Settings.from_env()
