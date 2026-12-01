"""Relógio da loja no fuso de Campo Grande, com data de referência opcional.

Os dados são um retrato de março de 2026 (último pedido em 22/03/2026). Com o relógio real, todo prazo de
troca já teria vencido e os pedidos "pendentes" teriam oito meses. `STORE_REFERENCE_DATE=2026-03-25`
congela a data da loja nesse retrato; a hora do dia continua a real, para o "aberto agora" fazer sentido.
"""
from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

STORE_TIMEZONE = ZoneInfo("America/Campo_Grande")


class StoreClock:
    def __init__(self, reference_date: date | None = None, fixed_time: datetime | None = None) -> None:
        self._reference_date = reference_date
        self._fixed_time = fixed_time

    def now(self) -> datetime:
        current = self._fixed_time or datetime.now(STORE_TIMEZONE)
        if self._reference_date is None:
            return current
        return current.replace(year=self._reference_date.year, month=self._reference_date.month,
                               day=self._reference_date.day)
