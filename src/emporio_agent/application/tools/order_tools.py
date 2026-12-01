"""Ferramentas de pedido, sempre com verificação de identidade (LGPD, manual seção 9).

Quem pede status ou troca precisa informar o número do pedido e o e-mail ou o telefone do cadastro.
Pedido inexistente e dado que não confere recebem a mesma resposta, para não revelar quais pedidos
existem.
"""
from __future__ import annotations

from emporio_agent.application.ports import CatalogRepository, Clock
from emporio_agent.domain.models import Customer, Order, OrderStatus
from emporio_agent.domain.returns import ReturnReason, assess_return
from emporio_agent.domain.text_matching import digits, normalize

MIN_PHONE_DIGITS = 8
STATUS_LABELS = {
    OrderStatus.PENDING: "aguardando confirmação de pagamento",
    OrderStatus.CONFIRMED: "pagamento confirmado, em separação",
    OrderStatus.SHIPPED: "enviado, a caminho",
    OrderStatus.DELIVERED: "entregue",
    OrderStatus.CANCELLED: "cancelado",
}
PAYMENT_LABELS = {"pix": "PIX", "debit": "cartão de débito", "boleto": "boleto bancário"}
NOT_VERIFIED = {"verified": False, "message": "Não encontrei pedido com esse número e esse contato. Confira o "
                "número do pedido e o e-mail ou telefone usados na compra."}


def payment_label(method: str) -> str:
    if method.startswith("credit_"):
        return f"cartão de crédito em {method.removeprefix('credit_')}"
    return PAYMENT_LABELS.get(method, method)


def contact_matches(customer: Customer, email_or_phone: str) -> bool:
    given = email_or_phone.strip()
    if "@" in given:
        return normalize(given) == normalize(customer.email)
    given_digits, phone_digits = digits(given), digits(customer.phone)
    return len(given_digits) >= MIN_PHONE_DIGITS and phone_digits.endswith(given_digits[-MIN_PHONE_DIGITS:])


class OrderTools:
    def __init__(self, catalog: CatalogRepository, clock: Clock) -> None:
        self._catalog = catalog
        self._clock = clock

    def _verified_order(self, order_id: int, email_or_phone: str) -> tuple[Order, Customer] | None:
        order = self._catalog.order_by_id(order_id)
        customer = self._catalog.customer_by_id(order.customer_id) if order else None
        if order is None or customer is None or not contact_matches(customer, email_or_phone):
            return None
        return order, customer

    def _items(self, order: Order) -> list[dict]:
        items = []
        for item in order.items:
            product = self._catalog.product_by_id(item.product_id)
            items.append({"product": product.name if product else f"produto {item.product_id}", "quantity": item.quantity})
        return items

    def get_order_status(self, order_id: int, email_or_phone: str) -> dict:
        found = self._verified_order(order_id, email_or_phone)
        if found is None:
            return NOT_VERIFIED
        order, customer = found
        return {
            "verified": True, "customer_first_name": customer.name.split()[0], "order_id": order.order_id,
            "status": order.status.value, "status_label": STATUS_LABELS[order.status],
            "order_date": order.order_date.isoformat(), "items": self._items(order), "total_brl": order.total_brl,
            "payment": payment_label(order.payment_method), "tracking_code": order.tracking_code,
            "estimated_delivery": order.estimated_delivery.isoformat() if order.estimated_delivery else None,
            "notes": order.notes,
            "tracking_hint": "Rastreio no site dos Correios ou da Jadlog." if order.tracking_code else None,
        }

    def check_return_eligibility(self, order_id: int, email_or_phone: str, reason: str) -> dict:
        found = self._verified_order(order_id, email_or_phone)
        if found is None:
            return NOT_VERIFIED
        try:
            return_reason = ReturnReason(reason)
        except ValueError:
            return {"verified": True, "error": f"Motivo inválido: use {[r.value for r in ReturnReason]}."}
        order, _ = found
        assessment = assess_return(order, return_reason, self._clock.now().date())
        return {
            "verified": True, "order_id": order.order_id, "order_status": order.status.value,
            "reason": return_reason.value, "eligible": assessment.eligible,
            "policy_section": assessment.policy_section, "explanation": assessment.explanation,
            "received_on": assessment.received_on.isoformat() if assessment.received_on else None,
            "deadline": assessment.deadline.isoformat() if assessment.deadline else None,
            "conditions": list(assessment.conditions), "today": self._clock.now().date().isoformat(),
        }
