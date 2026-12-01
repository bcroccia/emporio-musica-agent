from __future__ import annotations

import pytest

from emporio_agent.domain.models import Product, ProductStatus, Promotion
from emporio_agent.domain.pricing import max_installments_for, quote


def make_product(price: float) -> Product:
    return Product(1, "Violão Teste", 5, "", price, 3, ProductStatus.ACTIVE)


@pytest.mark.parametrize(("amount", "expected"), [
    (2199.0, 12),   # 183,25 >= 100
    (1100.0, 11),   # 12x daria 91,67 < 100
    (599.0, 6),     # 7x = 85,57 não chega aos 100 da faixa; 6x = 99,83 passa nos 80
    (159.9, 3),     # 3x = 53,30 >= 50
    (120.0, 2),     # 3x = 40 < 50
    (60.0, 1),
])
def test_max_installments_follow_tiers(amount: float, expected: int) -> None:
    assert max_installments_for(amount) == expected


def test_pix_discount_only_without_promotion() -> None:
    plain = quote(make_product(1000.0), None)
    assert plain.final_price == 1000.0 and plain.pix_price == 950.0


def test_promotion_is_not_cumulative_with_pix() -> None:
    promo = Promotion(1, 1, 20.0, "Desconto Exclusivo", True)
    result = quote(make_product(549.0), promo)
    assert result.final_price == 439.2
    assert result.pix_price == 439.2
    assert result.discount_percent == 20.0 and result.promotion_name == "Desconto Exclusivo"


def test_split_payment_only_above_two_thousand() -> None:
    assert not quote(make_product(2000.0), None).split_payment_allowed
    assert quote(make_product(2000.01), None).split_payment_allowed
