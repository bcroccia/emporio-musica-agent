from __future__ import annotations

from datetime import date, datetime

from emporio_agent.domain.models import Order, OrderStatus
from emporio_agent.domain.returns import ReturnReason, assess_return
from emporio_agent.domain.store_hours import store_status
from emporio_agent.domain.text_matching import normalize, stem, stems, strip_invisible


def order(status: OrderStatus, ordered: date, delivered: date | None) -> Order:
    return Order(1, 1, ordered, status, 100.0, "pix", "BR1", delivered, None)


def test_regret_within_seven_days_of_delivery() -> None:
    result = assess_return(order(OrderStatus.DELIVERED, date(2026, 3, 10), date(2026, 3, 20)),
                           ReturnReason.REGRET, date(2026, 3, 25))
    assert result.eligible and result.deadline == date(2026, 3, 27) and result.conditions


def test_regret_after_window_is_refused() -> None:
    result = assess_return(order(OrderStatus.DELIVERED, date(2026, 1, 5), date(2026, 1, 18)),
                           ReturnReason.REGRET, date(2026, 3, 25))
    assert not result.eligible and "Fora do prazo" in result.explanation


def test_defect_after_thirty_days_points_to_warranty() -> None:
    result = assess_return(order(OrderStatus.DELIVERED, date(2026, 2, 3), date(2026, 2, 17)),
                           ReturnReason.DEFECT, date(2026, 3, 25))
    assert not result.eligible and "garantia legal" in result.explanation


def test_not_delivered_orders_are_explained() -> None:
    shipped = assess_return(order(OrderStatus.SHIPPED, date(2026, 2, 15), date(2026, 2, 28)), ReturnReason.REGRET,
                            date(2026, 3, 1))
    pending = assess_return(order(OrderStatus.PENDING, date(2026, 3, 12), None), ReturnReason.REGRET, date(2026, 3, 13))
    assert "a caminho" in shipped.explanation and "ainda não foi enviado" in pending.explanation


def test_store_hours_saturday_and_sunday() -> None:
    assert store_status(datetime(2026, 3, 28, 12, 30)).is_open          # sábado 12h30
    closed = store_status(datetime(2026, 3, 28, 13, 0))
    assert not closed.is_open and closed.next_opening == "segunda-feira às 09:00"
    assert store_status(datetime(2026, 3, 24, 8, 0)).next_opening == "hoje às 09:00"


def test_text_matching_handles_accents_plurals_and_invisible_chars() -> None:
    assert normalize("Violões") == "violoes" and stem("violoes") == "violao"
    assert stems("Guitarras elétricas") == {"guitarra", "eletrica"}
    assert strip_invisible("•​ item") == "• item"
