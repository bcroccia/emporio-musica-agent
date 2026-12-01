"""Horário de funcionamento (manual, seção 2) e se a loja está aberta num instante dado."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time

# weekday(): segunda = 0 ... domingo = 6. Feriado não está no dado; é tratado como dia comum.
OPENING_HOURS: dict[int, tuple[time, time] | None] = {
    0: (time(9), time(18)), 1: (time(9), time(18)), 2: (time(9), time(18)),
    3: (time(9), time(18)), 4: (time(9), time(18)), 5: (time(9), time(13)), 6: None,
}
WEEKDAY_NAMES = ("segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo")


@dataclass(frozen=True)
class StoreStatus:
    is_open: bool
    local_time: str
    weekday: str
    next_opening: str | None


def _next_opening(now: datetime) -> str:
    for offset in range(0, 8):
        day = (now.weekday() + offset) % 7
        hours = OPENING_HOURS[day]
        if hours is None:
            continue
        if offset == 0 and now.time() >= hours[0]:
            continue
        label = "hoje" if offset == 0 else ("amanhã" if offset == 1 else WEEKDAY_NAMES[day])
        return f"{label} às {hours[0].strftime('%H:%M')}"
    return "em breve"


def store_status(now: datetime) -> StoreStatus:
    hours = OPENING_HOURS[now.weekday()]
    is_open = hours is not None and hours[0] <= now.time() < hours[1]
    return StoreStatus(is_open, now.strftime("%H:%M"), WEEKDAY_NAMES[now.weekday()],
                       None if is_open else _next_opening(now))
