"""Fixtures compartilhadas: dados reais da loja e um relógio congelado no retrato de março de 2026."""
from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

import pytest

from emporio_agent.infrastructure.csv_catalog_repository import CsvCatalogRepository
from emporio_agent.infrastructure.pdf_policy_retriever import BM25PolicyRetriever
from emporio_agent.infrastructure.store_clock import STORE_TIMEZONE, StoreClock

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
# Terça-feira, 10h em Campo Grande: loja aberta.
REFERENCE_NOW = datetime(2026, 3, 24, 10, 0, tzinfo=STORE_TIMEZONE)


@pytest.fixture(scope="session")
def catalog() -> CsvCatalogRepository:
    return CsvCatalogRepository(DATA_DIR)


@pytest.fixture(scope="session")
def policies() -> BM25PolicyRetriever:
    synonyms = {k: v for k, v in json.loads((DATA_DIR / "policy_synonyms.json").read_text()).items()
                if not k.startswith("_")}
    return BM25PolicyRetriever.from_pdf(DATA_DIR / "store_policies.pdf", synonyms)


@pytest.fixture()
def clock() -> StoreClock:
    return StoreClock(fixed_time=REFERENCE_NOW)


@pytest.fixture()
def today() -> date:
    return REFERENCE_NOW.date()
