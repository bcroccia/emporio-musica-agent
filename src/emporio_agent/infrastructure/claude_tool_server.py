"""Ponte entre o contrato de ferramentas da aplicação e o servidor MCP no processo do Claude Agent SDK."""
from __future__ import annotations

import json
import logging
from typing import Any

from claude_agent_sdk import create_sdk_mcp_server, tool
from claude_agent_sdk.types import McpSdkServerConfig

from emporio_agent.application.tools.store_toolset import ToolSpec

SERVER_NAME = "store"
logger = logging.getLogger(__name__)


def qualified_name(tool_name: str) -> str:
    return f"mcp__{SERVER_NAME}__{tool_name}"


def _wrap(spec: ToolSpec):  # noqa: ANN202 - devolve o SdkMcpTool criado pelo decorador do SDK
    @tool(spec.name, spec.description, spec.schema)
    async def handler(args: dict[str, Any]) -> dict[str, Any]:
        try:
            result = spec.handler(**args)
        except (TypeError, ValueError, KeyError) as error:
            logger.warning("tool %s failed: %s", spec.name, error)
            return {"content": [{"type": "text", "text": json.dumps({"error": str(error)}, ensure_ascii=False)}],
                    "is_error": True}
        return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, default=str)}]}

    return handler


def build_store_server(specs: list[ToolSpec]) -> McpSdkServerConfig:
    server = create_sdk_mcp_server(name=SERVER_NAME, version="1.0.0", tools=[_wrap(spec) for spec in specs])
    # Sem alwaysLoad, as ferramentas de MCP ficam atrás da busca de ferramentas e o modelo não as alcança.
    return {**server, "alwaysLoad": True}  # type: ignore[typeddict-unknown-key]
