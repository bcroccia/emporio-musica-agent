"""Ferramentas de informação da loja: dados cadastrais, horário agora, políticas, pagamento e transbordo."""
from __future__ import annotations

from emporio_agent.application.ports import Clock, HandoffQueue, HandoffRequest, PolicyRetriever
from emporio_agent.domain.pricing import (INSTALLMENT_TIERS, PIX_DISCOUNT_PERCENT, SPLIT_PAYMENT_THRESHOLD_BRL,
                                          max_installments_for, round_brl)
from emporio_agent.domain.store_hours import store_status

HANDOFF_RETURN_TIME = "até 24 horas úteis"


class StoreInfoTools:
    def __init__(self, profile: dict, policies: PolicyRetriever, handoffs: HandoffQueue, clock: Clock) -> None:
        self._profile = profile
        self._policies = policies
        self._handoffs = handoffs
        self._clock = clock

    def get_store_info(self) -> dict:
        status = store_status(self._clock.now())
        return {**self._profile, "now": {"open": status.is_open, "local_time": status.local_time,
                                         "weekday": status.weekday, "next_opening": status.next_opening}}

    def search_policies(self, query: str) -> dict:
        sections = self._policies.search(query)
        if not sections:
            return {"found": False, "message": "O manual não trata desse assunto. Não invente: ofereça um atendente."}
        return {"found": True, "sections": [{"section": s.section_id, "title": s.title, "text": s.text}
                                            for s in sections]}

    def calculate_payment_options(self, amount_brl: float, has_active_promotion: bool = False) -> dict:
        if amount_brl <= 0:
            return {"error": "O valor precisa ser positivo."}
        count = max_installments_for(amount_brl)
        return {
            "amount_brl": round_brl(amount_brl),
            "pix_brl": round_brl(amount_brl) if has_active_promotion
            else round_brl(amount_brl * (1 - PIX_DISCOUNT_PERCENT / 100)),
            "card_options": [{"installments": n, "installment_brl": round_brl(amount_brl / n)} for n in range(1, count + 1)
                             if n in (1, 2, 3, 6, 10, 12) or n == count],
            "rules": [f"até {tier}x: parcela mínima de R$ {minimum:.2f}" for tier, minimum in INSTALLMENT_TIERS],
            "split_payment_allowed": amount_brl > SPLIT_PAYMENT_THRESHOLD_BRL,
            "boleto": "à vista, compensação em até 3 dias úteis",
        }

    def request_human_handoff(self, session_id: str, reason: str, summary: str, customer_contact: str = "") -> dict:
        ticket = self._handoffs.register(HandoffRequest(session_id, reason, summary, customer_contact or None))
        return {"ticket": ticket, "return_time": HANDOFF_RETURN_TIME,
                "message": "Solicitação registrada e encaminhada à equipe."}
