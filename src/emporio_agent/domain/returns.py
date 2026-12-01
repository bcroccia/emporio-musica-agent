"""Elegibilidade de troca e devolução (manual, seções 4 e 8), calculada em código e não pelo modelo.

Suposição documentada: o dado não traz a data real de entrega, então um pedido `delivered` é
considerado recebido na `estimated_delivery`. Todos os pedidos têm rastreio ou entrega, então são
tratados como compra online (o direito de arrependimento da seção 4.1 vale para compra online).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from enum import Enum

from emporio_agent.domain.models import Order, OrderStatus

REGRET_DAYS = 7
DEFECT_EXCHANGE_DAYS = 30
PREFERENCE_DAYS = 7
LEGAL_WARRANTY_DAYS = 90


class ReturnReason(str, Enum):
    REGRET = "regret"
    DEFECT = "defect"
    PREFERENCE = "preference"


@dataclass(frozen=True)
class ReturnAssessment:
    eligible: bool
    reason: ReturnReason
    policy_section: str
    explanation: str
    received_on: date | None = None
    deadline: date | None = None
    days_since_reference: int | None = None
    conditions: tuple[str, ...] = field(default_factory=tuple)


REGRET_CONDITIONS = (
    "embalagem original, sem sinais de uso, com todos os acessórios e manuais",
    "reembolso na mesma forma de pagamento em até 10 dias úteis",
    "frete de devolução por conta da loja",
)
PREFERENCE_CONDITIONS = ("produto em perfeito estado e na embalagem original", "sujeito à disponibilidade do item desejado",
                         "diferença de valor cobrada ou reembolsada")


def _not_received(order: Order, reason: ReturnReason) -> ReturnAssessment | None:
    if order.status is OrderStatus.CANCELLED:
        return ReturnAssessment(False, reason, "4", "O pedido está cancelado; não há o que devolver.")
    if order.status in (OrderStatus.PENDING, OrderStatus.CONFIRMED):
        return ReturnAssessment(False, reason, "4.1", "O pedido ainda não foi enviado. O pedido de cancelamento "
                                "segue para a equipe, que confirma o estorno.")
    if order.status is OrderStatus.SHIPPED:
        return ReturnAssessment(False, reason, "4.1", "O pedido está a caminho. O prazo de 7 dias começa a contar "
                                "no recebimento; em caso de avaria, recuse a entrega (seção 5.2).")
    return None


def _window(order: Order, reason: ReturnReason, start: date, days: int, today: date,
            section: str, conditions: tuple[str, ...]) -> ReturnAssessment:
    deadline = start + timedelta(days=days)
    elapsed = (today - start).days
    eligible = elapsed <= days
    verdict = "Dentro do prazo" if eligible else "Fora do prazo"
    return ReturnAssessment(eligible, reason, section, f"{verdict}: {days} dias corridos a partir de "
                            f"{start.strftime('%d/%m/%Y')}.", order.estimated_delivery, deadline, elapsed,
                            conditions if eligible else ())


def assess_return(order: Order, reason: ReturnReason, today: date) -> ReturnAssessment:
    if blocked := _not_received(order, reason):
        return blocked
    received = order.estimated_delivery or order.order_date
    if reason is ReturnReason.REGRET:
        return _window(order, reason, received, REGRET_DAYS, today, "4.1", REGRET_CONDITIONS)
    if reason is ReturnReason.PREFERENCE:
        return _window(order, reason, received, PREFERENCE_DAYS, today, "4.3", PREFERENCE_CONDITIONS)
    exchange = _window(order, reason, order.order_date, DEFECT_EXCHANGE_DAYS, today, "4.2",
                       ("defeito de fabricação; mau uso, queda e umidade não são cobertos",))
    if exchange.eligible:
        return exchange
    warranty_left = LEGAL_WARRANTY_DAYS - (today - received).days
    tail = (f" A garantia legal de 90 dias ainda vale por {warranty_left} dias; a loja pode intermediar o "
            "acionamento com o fabricante." if warranty_left >= 0 else
            " A garantia legal de 90 dias terminou; resta a garantia do fabricante, conforme o certificado.")
    return ReturnAssessment(False, reason, "4.2 e 8", exchange.explanation + tail, received,
                            exchange.deadline, exchange.days_since_reference)
