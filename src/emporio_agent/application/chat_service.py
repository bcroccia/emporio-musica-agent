"""Caso de uso central: receber a mensagem do cliente, responder e guardar o histórico."""
from __future__ import annotations

import re
from dataclasses import dataclass

from emporio_agent.application.chat_cards import ChatCardBuilder
from emporio_agent.application.ports import AgentReply, AgentRuntime, ConversationStore

MAX_MESSAGE_CHARS = 2000
HISTORY_WINDOW = 20
SESSION_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
FALLBACK_REPLY = ("Tive um problema para consultar o sistema agora. Pode tentar de novo em instantes? "
                  "Se preferir, falo com a equipe pelo (67) 3341-4444.")


class InvalidMessageError(ValueError):
    """Mensagem vazia, longa demais ou com sessão inválida."""


class AgentUnavailableError(RuntimeError):
    """O runtime do modelo falhou; a conversa segue com resposta de contingência."""


@dataclass(frozen=True)
class ChatResult:
    reply: str
    tools_used: tuple[str, ...]
    degraded: bool = False
    cards: tuple[dict, ...] = ()


class ChatService:
    def __init__(self, runtime: AgentRuntime, store: ConversationStore, cards: ChatCardBuilder | None = None) -> None:
        self._runtime = runtime
        self._store = store
        self._cards = cards

    @staticmethod
    def _validate(session_id: str, message: str) -> str:
        if not SESSION_ID_PATTERN.match(session_id):
            raise InvalidMessageError("session_id deve ter de 1 a 64 caracteres: letras, números, _ ou -.")
        text = message.strip()
        if not text:
            raise InvalidMessageError("A mensagem está vazia.")
        if len(text) > MAX_MESSAGE_CHARS:
            raise InvalidMessageError(f"A mensagem passa de {MAX_MESSAGE_CHARS} caracteres.")
        return text

    async def handle(self, session_id: str, message: str) -> ChatResult:
        text = self._validate(session_id, message)
        history = self._store.history(session_id, HISTORY_WINDOW)
        self._store.append(session_id, "customer", text)
        try:
            reply: AgentReply = await self._runtime.reply(session_id, text, history)
        except AgentUnavailableError:
            self._store.append(session_id, "assistant", FALLBACK_REPLY)
            return ChatResult(FALLBACK_REPLY, (), degraded=True)
        self._store.append(session_id, "assistant", reply.text)
        cards = tuple(self._cards.build(reply.tool_outputs)) if self._cards else ()
        return ChatResult(reply.text, reply.tools_used, cards=cards)

    def history(self, session_id: str) -> list[dict]:
        return [{"role": t.role, "text": t.text, "created_at": t.created_at}
                for t in self._store.history(session_id, HISTORY_WINDOW * 5)]

    async def close(self) -> None:
        await self._runtime.close()
