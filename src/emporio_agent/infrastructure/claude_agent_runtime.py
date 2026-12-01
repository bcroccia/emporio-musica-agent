"""Runtime do agente sobre o Claude Agent SDK, pela assinatura do Claude (sem chave de API obrigatória).

Uma sessão viva do SDK por conversa: abrir o processo custa de 8 a 17 s; com a sessão aberta, cada
mensagem leva poucos segundos. Sessões ociosas fecham sozinhas. Se o processo cair (reinício do
servidor), a conversa é retomada com o histórico salvo no SQLite, injetado na primeira mensagem.
"""
from __future__ import annotations

import asyncio
import json
import logging
import time
from dataclasses import dataclass, field

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ClaudeSDKClient, ClaudeSDKError,
                              ResultMessage, TextBlock, ToolResultBlock, ToolUseBlock, UserMessage)

from emporio_agent.application.chat_service import AgentUnavailableError
from emporio_agent.application.persona import build_system_prompt
from emporio_agent.application.ports import AgentReply, ChatTurn, Clock, ToolOutput
from emporio_agent.application.tools.store_toolset import StoreToolset
from emporio_agent.infrastructure.claude_tool_server import build_store_server, qualified_name

logger = logging.getLogger(__name__)
IDLE_SECONDS = 15 * 60
MAX_LIVE_SESSIONS = 20
MAX_AGENT_TURNS = 12
RESUME_TURNS = 12
TOOL_PREFIX = qualified_name("")


@dataclass
class _LiveSession:
    client: ClaudeSDKClient
    last_used: float = field(default_factory=time.monotonic)
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    fresh: bool = True


def tool_output(call: ToolUseBlock | None, block: ToolResultBlock) -> ToolOutput | None:
    """Resultado de ferramenta da loja como dado; ferramenta alheia, erro ou texto não-JSON ficam de fora."""
    if call is None or not call.name.startswith(TOOL_PREFIX) or block.is_error:
        return None
    parts = block.content if isinstance(block.content, list) else [{"type": "text", "text": block.content or ""}]
    text = "".join(part.get("text", "") for part in parts if isinstance(part, dict))
    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        return None
    return ToolOutput(call.name.removeprefix(TOOL_PREFIX), dict(call.input), result) if isinstance(result, dict) else None


def resume_preamble(history: list[ChatTurn]) -> str:
    lines = [f"{'Cliente' if t.role == 'customer' else 'Você'}: {t.text}" for t in history[-RESUME_TURNS:]]
    return ("[Contexto: conversa retomada. Mensagens anteriores, só para referência]\n" + "\n".join(lines)
            + "\n[Fim do contexto]\n\n")


class ClaudeAgentRuntime:
    def __init__(self, toolset: StoreToolset, clock: Clock, model: str, effort: str | None = None) -> None:
        self._toolset = toolset
        self._clock = clock
        self._model = model
        self._effort = effort
        self._sessions: dict[str, _LiveSession] = {}

    def _options(self, session_id: str) -> ClaudeAgentOptions:
        specs = self._toolset.specs(session_id)
        return ClaudeAgentOptions(
            system_prompt=build_system_prompt(self._clock.now()), model=self._model,
            mcp_servers={"store": build_store_server(specs)}, strict_mcp_config=True,
            tools=[], allowed_tools=[qualified_name(spec.name) for spec in specs],
            setting_sources=[], max_turns=MAX_AGENT_TURNS, permission_mode="dontAsk",
            effort=self._effort,  # type: ignore[arg-type]
        )

    async def _session(self, session_id: str) -> _LiveSession:
        await self._evict_idle()
        if session_id not in self._sessions:
            client = ClaudeSDKClient(options=self._options(session_id))
            await client.connect()
            self._sessions[session_id] = _LiveSession(client)
        return self._sessions[session_id]

    async def _evict_idle(self) -> None:
        now = time.monotonic()
        stale = [sid for sid, s in self._sessions.items() if now - s.last_used > IDLE_SECONDS]
        if len(self._sessions) - len(stale) >= MAX_LIVE_SESSIONS:
            stale.append(min(self._sessions, key=lambda sid: self._sessions[sid].last_used))
        for sid in set(stale):
            await self._drop(sid)

    async def _drop(self, session_id: str) -> None:
        session = self._sessions.pop(session_id, None)
        if session is not None:
            try:
                await session.client.disconnect()
            except ClaudeSDKError as error:
                logger.warning("disconnect failed for %s: %s", session_id, error)

    async def _collect(self, client: ClaudeSDKClient) -> AgentReply:
        final_text: list[str] = []
        calls: dict[str, ToolUseBlock] = {}
        outputs: list[ToolOutput] = []
        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                if any(isinstance(block, ToolUseBlock) for block in message.content):
                    final_text = []  # texto antes de usar ferramenta é preâmbulo ("vou consultar")
                for block in message.content:
                    if isinstance(block, ToolUseBlock):
                        calls[block.id] = block
                    elif isinstance(block, TextBlock) and block.text.strip():
                        final_text.append(block.text.strip())
            elif isinstance(message, UserMessage) and isinstance(message.content, list):
                outputs += [output for block in message.content if isinstance(block, ToolResultBlock)
                            and (output := tool_output(calls.get(block.tool_use_id), block)) is not None]
            elif isinstance(message, ResultMessage) and message.is_error:
                raise AgentUnavailableError(f"resultado com erro: {message.subtype}")
        if not final_text:
            raise AgentUnavailableError("o modelo não produziu resposta em texto")
        tools = tuple(block.name.removeprefix(TOOL_PREFIX) for block in calls.values())
        return AgentReply("\n\n".join(final_text), tools, tuple(outputs))

    async def reply(self, session_id: str, message: str, history: list[ChatTurn]) -> AgentReply:
        try:
            session = await self._session(session_id)
            async with session.lock:
                prompt = (resume_preamble(history) + message) if session.fresh and history else message
                session.fresh = False
                session.last_used = time.monotonic()
                await session.client.query(prompt)
                return await self._collect(session.client)
        except (ClaudeSDKError, OSError) as error:
            logger.exception("agent runtime failed for session %s", session_id)
            await self._drop(session_id)
            raise AgentUnavailableError(str(error)) from error

    async def close(self) -> None:
        for session_id in list(self._sessions):
            await self._drop(session_id)
