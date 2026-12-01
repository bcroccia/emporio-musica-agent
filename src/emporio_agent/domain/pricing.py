"""Preço final, desconto do PIX e parcelamento (manual, seções 3 e 6.2).

O manual se contradiz: a tabela da seção 3 diz "até 12x, parcela mínima de R$ 100", e a seção 3.1
detalha faixas (até 3x, 4x a 6x, 7x a 12x). Seguimos a 3.1, que é a regra específica, e lemos
"sem valor mínimo (exceto abaixo de R$ 50,00)" como parcela mínima de R$ 50 até 3x.
"""
from __future__ import annotations

from dataclasses import dataclass

from emporio_agent.domain.models import Product, Promotion

PIX_DISCOUNT_PERCENT = 5.0
MAX_INSTALLMENTS = 12
# (quantidade máxima de parcelas da faixa, parcela mínima da faixa)
INSTALLMENT_TIERS: tuple[tuple[int, float], ...] = ((3, 50.0), (6, 80.0), (12, 100.0))
SPLIT_PAYMENT_THRESHOLD_BRL = 2000.0


@dataclass(frozen=True)
class PriceQuote:
    list_price: float
    final_price: float
    discount_percent: float
    promotion_name: str | None
    pix_price: float
    max_installments: int
    installment_value: float
    split_payment_allowed: bool


def round_brl(value: float) -> float:
    return round(value + 1e-9, 2)


def min_installment_for(count: int) -> float:
    for tier_max, minimum in INSTALLMENT_TIERS:
        if count <= tier_max:
            return minimum
    return INSTALLMENT_TIERS[-1][1]


def max_installments_for(amount: float) -> int:
    """Maior número de parcelas sem juros em que cada parcela respeita o mínimo da faixa."""
    for count in range(MAX_INSTALLMENTS, 1, -1):
        if amount / count >= min_installment_for(count):
            return count
    return 1


def quote(product: Product, active_promotion: Promotion | None) -> PriceQuote:
    discount = active_promotion.discount_percent if active_promotion else 0.0
    final = round_brl(product.price_brl * (1 - discount / 100))
    # PIX não acumula com promoção (seção 6.2): só vale sobre o preço de tabela.
    pix = final if active_promotion else round_brl(final * (1 - PIX_DISCOUNT_PERCENT / 100))
    installments = max_installments_for(final)
    return PriceQuote(
        list_price=product.price_brl, final_price=final, discount_percent=discount,
        promotion_name=active_promotion.description if active_promotion else None, pix_price=pix,
        max_installments=installments, installment_value=round_brl(final / installments),
        split_payment_allowed=final > SPLIT_PAYMENT_THRESHOLD_BRL,
    )
