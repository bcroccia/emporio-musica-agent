"""Cartões da interface: vêm do resultado das ferramentas e só mostram cliente depois da verificação."""
from __future__ import annotations

from claude_agent_sdk import ToolResultBlock, ToolUseBlock

from emporio_agent.application.chat_cards import ChatCardBuilder
from emporio_agent.application.contact_mask import mask_contact
from emporio_agent.application.ports import ToolOutput
from emporio_agent.infrastructure.claude_agent_runtime import tool_output

PHOTO = {"url": "/media/products/classical.jpg", "author": "Autora", "license": "CC BY-SA 4.0"}


class FixedPhotos:
    def photo_for(self, name: str, category: str) -> dict | None:
        return PHOTO if category == "Violões" else None


def build(*outputs: ToolOutput) -> list[dict]:
    return ChatCardBuilder(FixedPhotos()).build(outputs)


def test_product_list_carries_prices_from_the_tool_and_a_photo() -> None:
    view = {"product_id": 15, "name": "Takamine GD20", "category": "Violões", "final_price_brl": 2199.0,
            "pix_price_brl": 2089.05, "card": {"max_installments_no_interest": 12, "installment_brl": 183.25}}
    cards = build(ToolOutput("search_products", {}, {"results": [view] * 8, "total_matches": 8}))
    assert cards[0]["type"] == "product_list" and len(cards[0]["products"]) == 6
    assert cards[0]["products"][0]["pix_price_brl"] == 2089.05 and cards[0]["products"][0]["photo"] == PHOTO


def test_customer_card_only_after_verification_with_masked_contact() -> None:
    verified = {"verified": True, "customer_first_name": "Pedro", "order_id": 1, "status": "delivered"}
    cards = build(ToolOutput("get_order_status", {"order_id": 1, "email_or_phone": "pedro.oliveira@jmail.com"}, verified))
    assert [card["type"] for card in cards] == ["customer", "order"]
    assert cards[0] == {"type": "customer", "first_name": "Pedro", "verified_by": "p•••@jmail.com", "order_id": 1}
    refused = build(ToolOutput("get_order_status", {"order_id": 1, "email_or_phone": "x@y.com"}, {"verified": False}))
    assert refused == [{"type": "verification_failed"}]


def test_repeated_order_lookup_shows_one_profile_and_errors_show_nothing() -> None:
    verified = {"verified": True, "customer_first_name": "Pedro", "order_id": 1}
    lookup = ToolOutput("get_order_status", {"email_or_phone": "(67) 98432-1098"}, verified)
    assert [card["type"] for card in build(lookup, lookup)] == ["customer", "order"]
    assert build(ToolOutput("calculate_payment_options", {}, {"error": "valor inválido"})) == []
    assert build(ToolOutput("search_policies", {}, {"found": True})) == []


def test_mask_contact() -> None:
    assert mask_contact("ana@coldmail.com") == "a•••@coldmail.com"
    assert mask_contact("(67) 98432-1098") == "•••1098"
    assert mask_contact("12") == "•••"


def test_tool_output_reads_store_results_and_skips_the_rest() -> None:
    call = ToolUseBlock(id="t1", name="mcp__store__get_store_info", input={})
    block = ToolResultBlock(tool_use_id="t1", content=[{"type": "text", "text": '{"name": "Empório"}'}])
    assert tool_output(call, block) == ToolOutput("get_store_info", {}, {"name": "Empório"})
    foreign = ToolUseBlock(id="t2", name="Bash", input={})
    assert tool_output(foreign, ToolResultBlock(tool_use_id="t2", content="{}")) is None
    assert tool_output(call, ToolResultBlock(tool_use_id="t1", content="não é json")) is None
