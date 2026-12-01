"""Contato mascarado para a tela: mostra só o suficiente para o cliente reconhecer o próprio dado."""
from __future__ import annotations

from emporio_agent.domain.text_matching import digits

VISIBLE_PHONE_DIGITS = 4
MASK = "•••"


def mask_contact(email_or_phone: str) -> str:
    value = email_or_phone.strip()
    if "@" in value:
        local, _, domain = value.partition("@")
        return f"{local[:1]}{MASK}@{domain}" if local and domain else MASK
    phone = digits(value)
    return f"{MASK}{phone[-VISIBLE_PHONE_DIGITS:]}" if len(phone) >= VISIBLE_PHONE_DIGITS else MASK
