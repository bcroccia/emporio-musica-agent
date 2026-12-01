"""Adaptadores de dado: CSV, PDF de políticas, relógio e ponte de ferramentas para o SDK."""
from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

import pytest

from emporio_agent.application.ports import ChatTurn
from emporio_agent.application.tools.store_toolset import ToolSpec
from emporio_agent.infrastructure.claude_agent_runtime import resume_preamble
from emporio_agent.infrastructure.claude_tool_server import _wrap, build_store_server
from emporio_agent.infrastructure.csv_catalog_repository import CatalogDataError, CsvCatalogRepository
from emporio_agent.infrastructure.pdf_policy_retriever import BM25PolicyRetriever
from emporio_agent.infrastructure.store_clock import STORE_TIMEZONE, StoreClock


def test_catalog_loads_and_groups_order_items(catalog: CsvCatalogRepository) -> None:
    assert len(catalog.products()) == 65 and len(catalog.categories()) == 9
    assert [i.product_id for i in catalog.order_by_id(20).items] == [107, 84]
    assert catalog.active_promotion(96) is None  # duas promoções no histórico, nenhuma ativa
    assert catalog.find_customer("67 99812-3456").name == "Lucas Mendes da Silva"


def test_catalog_rejects_broken_csv(tmp_path: Path) -> None:
    for name in ("categories", "products", "customers", "promotions", "orders", "order_items"):
        (tmp_path / f"{name}.csv").write_text((Path(__file__).resolve().parents[2] / "data" / f"{name}.csv").read_text())
    (tmp_path / "products.csv").write_text("product_id,price_brl,name,category_id,description,stock_quantity,status,"
                                           "specs,created_at\n1,abc,X,1,d,1,active,{},2020-01-01\n")
    with pytest.raises(CatalogDataError, match="products.csv, linha 2"):
        CsvCatalogRepository(tmp_path)


@pytest.mark.parametrize(("query", "section"), [
    ("me arrependi da compra, posso devolver?", "4.1"), ("posso parcelar em 10x?", "3.1"),
    ("vocês abrem sábado?", "2"), ("boquilha de sax tem troca?", "4.4"), ("aceita pix?", "3"),
    ("como vocês usam meus dados?", "9"), ("qual o endereço?", "1.2"),
])
def test_policy_search_finds_the_right_section(policies: BM25PolicyRetriever, query: str, section: str) -> None:
    assert policies.search(query)[0].section_id == section


def test_policy_sections_are_clean(policies: BM25PolicyRetriever) -> None:
    ids = [s.section_id for s in policies.sections]
    assert len(ids) == len(set(ids)) and "​" not in "".join(s.text for s in policies.sections)


def test_reference_date_keeps_real_time_of_day() -> None:
    fixed = datetime(2026, 12, 1, 15, 30, tzinfo=STORE_TIMEZONE)
    now = StoreClock(date(2026, 3, 25), fixed_time=fixed).now()
    assert (now.date(), now.hour, now.minute) == (date(2026, 3, 25), 15, 30)


async def test_tool_bridge_serializes_results_and_errors() -> None:
    def boom(**_: object) -> dict:
        raise ValueError("quebrou")

    ok = await _wrap(ToolSpec("ping", "d", {"type": "object", "properties": {}}, lambda: {"preço": 1})).handler({})
    failed = await _wrap(ToolSpec("boom", "d", {"type": "object", "properties": {}}, boom)).handler({})
    assert json.loads(ok["content"][0]["text"]) == {"preço": 1}
    assert failed["is_error"] and "quebrou" in failed["content"][0]["text"]
    assert build_store_server([])["alwaysLoad"] is True


def test_resume_preamble_labels_turns() -> None:
    text = resume_preamble([ChatTurn("customer", "quero violão", ""), ChatTurn("assistant", "temos vários", "")])
    assert "Cliente: quero violão" in text and "Você: temos vários" in text
