"""Raiz de composição: lê a configuração do ambiente, valida e monta o grafo de objetos uma vez só."""
from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path

from pydantic import BaseModel, Field, field_validator

from emporio_agent.application.chat_cards import ChatCardBuilder
from emporio_agent.application.chat_service import ChatService
from emporio_agent.application.tools.catalog_tools import CatalogTools
from emporio_agent.application.tools.order_tools import OrderTools
from emporio_agent.application.tools.store_info_tools import StoreInfoTools
from emporio_agent.application.tools.store_toolset import StoreToolset
from emporio_agent.infrastructure.claude_agent_runtime import ClaudeAgentRuntime
from emporio_agent.infrastructure.csv_catalog_repository import CsvCatalogRepository
from emporio_agent.infrastructure.json_product_photos import JsonProductPhotoResolver
from emporio_agent.infrastructure.jsonl_handoff_queue import JsonlHandoffQueue
from emporio_agent.infrastructure.pdf_policy_retriever import BM25PolicyRetriever
from emporio_agent.infrastructure.sqlite_conversation_store import SqliteConversationStore
from emporio_agent.infrastructure.store_clock import StoreClock

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseModel):
    data_dir: Path = PROJECT_ROOT / "data"
    var_dir: Path = PROJECT_ROOT / "var"
    model: str = "sonnet"
    effort: str | None = Field(default="low", pattern="^(low|medium|high|xhigh|max)$")
    reference_date: date | None = None

    @field_validator("data_dir")
    @classmethod
    def data_dir_exists(cls, value: Path) -> Path:
        if not (value / "products.csv").is_file():
            raise ValueError(f"{value} não tem products.csv")
        return value

    @classmethod
    def from_env(cls) -> Settings:
        raw = {"data_dir": os.getenv("EMPORIO_DATA_DIR"), "var_dir": os.getenv("EMPORIO_VAR_DIR"),
               "model": os.getenv("EMPORIO_MODEL"), "effort": os.getenv("EMPORIO_EFFORT"),
               "reference_date": os.getenv("STORE_REFERENCE_DATE") or None}
        return cls(**{key: value for key, value in raw.items() if value is not None})

PHOTOS_FILE = "product_photos.json"
PHOTOS_DIR = "product_photos"


def _json_without_comments(path: Path) -> dict:
    return {k: v for k, v in json.loads(path.read_text(encoding="utf-8")).items() if not k.startswith("_")}


def build_toolset(settings: Settings, clock: StoreClock) -> StoreToolset:
    catalog = CsvCatalogRepository(settings.data_dir)
    policies = BM25PolicyRetriever.from_pdf(settings.data_dir / "store_policies.pdf",
                                            _json_without_comments(settings.data_dir / "policy_synonyms.json"))
    handoffs = JsonlHandoffQueue(settings.var_dir / "handoffs.jsonl")
    profile = _json_without_comments(settings.data_dir / "store_profile.json")
    return StoreToolset(CatalogTools(catalog), OrderTools(catalog, clock),
                        StoreInfoTools(profile, policies, handoffs, clock))


def build_chat_service(settings: Settings | None = None) -> ChatService:
    settings = settings or Settings.from_env()
    clock = StoreClock(settings.reference_date)
    runtime = ClaudeAgentRuntime(build_toolset(settings, clock), clock, settings.model, settings.effort)
    cards = ChatCardBuilder(JsonProductPhotoResolver(settings.data_dir / PHOTOS_FILE))
    return ChatService(runtime, SqliteConversationStore(settings.var_dir / "conversations.db"), cards)
