"""Cartões que a interface desenha a partir do que as ferramentas devolveram no turno.

O texto da resposta continua vindo do modelo; os cartões vêm direto do resultado das ferramentas,
então preço, prazo e status na tela são os mesmos que o código calculou. Dado de cliente só vira
cartão depois da verificação de identidade, e o contato aparece mascarado (LGPD, manual seção 9).
"""
from __future__ import annotations

from typing import Callable

from emporio_agent.application.contact_mask import mask_contact
from emporio_agent.application.ports import ProductPhotoResolver, ToolOutput

MAX_LISTED_PRODUCTS = 6
CardFactory = Callable[[ToolOutput], list[dict]]


class ChatCardBuilder:
    def __init__(self, photos: ProductPhotoResolver) -> None:
        self._photos = photos
        self._factories: dict[str, CardFactory] = {
            "search_products": self._product_list,
            "get_product_details": self._product_detail,
            "get_order_status": self._order,
            "check_return_eligibility": self._return,
            "calculate_payment_options": self._payment,
            "get_store_info": self._store,
        }

    def build(self, outputs: tuple[ToolOutput, ...]) -> list[dict]:
        cards: list[dict] = []
        for output in outputs:
            factory = self._factories.get(output.name)
            if factory and "error" not in output.result:
                cards.extend(factory(output))
        return _without_repeated_profile(cards)

    def _product(self, view: dict) -> dict:
        card = {key: view.get(key) for key in ("product_id", "name", "category", "availability", "stock_quantity",
                                               "list_price_brl", "final_price_brl", "active_promotion",
                                               "pix_price_brl", "pix_note", "card", "description", "specs")}
        card["photo"] = self._photos.photo_for(view.get("name", ""), view.get("category", ""))
        return card

    def _product_list(self, output: ToolOutput) -> list[dict]:
        results = output.result.get("results") or []
        if not results:
            return []
        return [{"type": "product_list", "total_matches": output.result.get("total_matches", len(results)),
                 "products": [self._product(view) for view in results[:MAX_LISTED_PRODUCTS]]}]

    def _product_detail(self, output: ToolOutput) -> list[dict]:
        if not output.result.get("found"):
            return []
        return [{"type": "product", "product": self._product(output.result["product"])}]

    def _customer(self, output: ToolOutput) -> dict:
        return {"type": "customer", "first_name": output.result.get("customer_first_name"),
                "verified_by": mask_contact(str(output.arguments.get("email_or_phone", ""))),
                "order_id": output.result.get("order_id")}

    def _order(self, output: ToolOutput) -> list[dict]:
        result = output.result
        if not result.get("verified"):
            return [{"type": "verification_failed"}]
        order = {key: result.get(key) for key in ("order_id", "status", "status_label", "order_date", "items",
                                                  "total_brl", "payment", "tracking_code", "estimated_delivery")}
        return [self._customer(output), {"type": "order", **order}]

    def _return(self, output: ToolOutput) -> list[dict]:
        result = output.result
        if not result.get("verified"):
            return [{"type": "verification_failed"}]
        keys = ("order_id", "reason", "eligible", "policy_section", "explanation", "deadline", "conditions", "today")
        return [{"type": "return", **{key: result.get(key) for key in keys}}]

    def _payment(self, output: ToolOutput) -> list[dict]:
        keys = ("amount_brl", "pix_brl", "card_options", "split_payment_allowed", "boleto")
        return [{"type": "payment", **{key: output.result.get(key) for key in keys}}]

    def _store(self, output: ToolOutput) -> list[dict]:
        keys = ("name", "address", "phone_whatsapp", "email", "opening_hours", "now")
        return [{"type": "store", **{key: output.result.get(key) for key in keys}}]


def _without_repeated_profile(cards: list[dict]) -> list[dict]:
    """O perfil verificado aparece uma vez por turno, mesmo que o modelo consulte o pedido duas vezes."""
    seen: set[tuple] = set()
    kept = []
    for card in cards:
        identity = (card["type"], card.get("order_id"), card.get("product_id"))
        if card["type"] in {"customer", "order", "verification_failed"} and identity in seen:
            continue
        seen.add(identity)
        kept.append(card)
    return kept
