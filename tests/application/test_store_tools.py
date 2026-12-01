"""Ferramentas contra os dados reais da loja: o que o modelo recebe precisa estar certo antes de tudo."""
from __future__ import annotations

from pathlib import Path

import pytest

from emporio_agent.application.tools.catalog_tools import CatalogTools
from emporio_agent.application.tools.order_tools import OrderTools
from emporio_agent.application.tools.store_info_tools import StoreInfoTools
from emporio_agent.infrastructure.csv_catalog_repository import CsvCatalogRepository
from emporio_agent.infrastructure.jsonl_handoff_queue import JsonlHandoffQueue
from emporio_agent.infrastructure.pdf_policy_retriever import BM25PolicyRetriever
from emporio_agent.infrastructure.store_clock import StoreClock


@pytest.fixture()
def catalog_tools(catalog: CsvCatalogRepository) -> CatalogTools:
    return CatalogTools(catalog)


@pytest.fixture()
def order_tools(catalog: CsvCatalogRepository, clock: StoreClock) -> OrderTools:
    return OrderTools(catalog, clock)


@pytest.fixture()
def info_tools(policies: BM25PolicyRetriever, clock: StoreClock, tmp_path: Path) -> StoreInfoTools:
    profile = {"address": "Rua 14 de Maio, 3200", "phone_whatsapp": "(67) 3341-4444"}
    return StoreInfoTools(profile, policies, JsonlHandoffQueue(tmp_path / "h.jsonl"), clock)


def test_guitars_up_to_one_thousand_are_available_and_cheap_enough(catalog_tools: CatalogTools) -> None:
    result = catalog_tools.search_products(category="violões", max_price=1000, limit=50)
    names = [item["name"] for item in result["results"]]
    assert names and all(item["final_price_brl"] <= 1000 for item in result["results"])
    assert all(item["availability"] in {"available", "low_stock"} for item in result["results"])
    assert "Giannini GF-3D Dreadnought Sunburst" not in names  # estoque zero
    assert "Shelby SN-7C 7 Cordas Nylon Natural" not in names  # descontinuado


def test_product_details_by_partial_name_with_promotion(catalog_tools: CatalogTools) -> None:
    takamine = catalog_tools.get_product_details("Takamine GD20")["product"]
    assert takamine["name"].startswith("Takamine GD20") and takamine["final_price_brl"] == 2199.0
    assert takamine["pix_price_brl"] == 2089.05
    crafter = catalog_tools.get_product_details("Crafter HT-100")["product"]
    assert crafter["active_promotion"] == {"name": "Desconto Exclusivo", "discount_percent": 18.0}
    assert crafter["final_price_brl"] == crafter["pix_price_brl"] == 1967.18


def test_out_of_stock_product_offers_alternatives(catalog_tools: CatalogTools) -> None:
    result = catalog_tools.get_product_details("Giannini GF-3D")
    assert result["product"]["availability"] == "out_of_stock"
    assert result["alternatives"] and all(a["availability"] != "out_of_stock" for a in result["alternatives"])


def test_unknown_product_is_reported_not_invented(catalog_tools: CatalogTools) -> None:
    assert catalog_tools.get_product_details("Fender Jazz Bass 1962")["found"] is False


def test_order_requires_matching_contact(order_tools: OrderTools) -> None:
    assert order_tools.get_order_status(15, "qualquer@exemplo.com")["verified"] is False
    assert order_tools.get_order_status(999, "lucas.mendes@jmail.com")["verified"] is False
    status = order_tools.get_order_status(8, "(67) 99654-7821")
    assert status["verified"] and status["status"] == "shipped" and status["tracking_code"] == "BRJL5544332BR"


def test_return_eligibility_is_computed(order_tools: OrderTools) -> None:
    late = order_tools.check_return_eligibility(4, "lucas.mendes@jmail.com", "regret")
    assert late["verified"] and late["eligible"] is False
    bad_reason = order_tools.check_return_eligibility(4, "lucas.mendes@jmail.com", "capricho")
    assert "Motivo inválido" in bad_reason["error"]


def test_policies_and_store_info(info_tools: StoreInfoTools) -> None:
    sections = info_tools.search_policies("me arrependi, posso devolver?")["sections"]
    assert sections[0]["section"] == "4.1"
    info = info_tools.get_store_info()
    assert info["now"]["open"] is True and info["phone_whatsapp"] == "(67) 3341-4444"


def test_payment_options_and_handoff(info_tools: StoreInfoTools) -> None:
    options = info_tools.calculate_payment_options(1100.0)
    assert options["pix_brl"] == 1045.0 and options["card_options"][-1]["installments"] == 11
    assert info_tools.calculate_payment_options(500.0, has_active_promotion=True)["pix_brl"] == 500.0
    ticket = info_tools.request_human_handoff("s1", "reclamação", "Violão chegou riscado")
    assert ticket["ticket"].startswith("EM-") and "24 horas" in ticket["return_time"]
