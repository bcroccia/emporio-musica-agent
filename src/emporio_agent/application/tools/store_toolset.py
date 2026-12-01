"""As oito ferramentas da loja reunidas, com o contrato (nome, descrição e parâmetros) que o modelo enxerga.

O contrato mora na aplicação e não no adaptador do SDK: trocar de provedor de modelo não muda as
ferramentas, só a ponte. Cada descrição diz QUANDO usar, que é o que orienta a escolha do modelo.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from emporio_agent.application.tools.catalog_tools import CatalogTools
from emporio_agent.application.tools.order_tools import OrderTools
from emporio_agent.application.tools.store_info_tools import StoreInfoTools

ORDER_ID = {"type": "integer", "description": "Número do pedido informado pelo cliente"}
CONTACT = {"type": "string", "description": "E-mail ou telefone usado na compra, informado pelo cliente"}


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    schema: dict
    handler: Callable[..., dict]


def _schema(properties: dict, required: list[str]) -> dict:
    return {"type": "object", "properties": properties, "required": required, "additionalProperties": False}


@dataclass(frozen=True)
class StoreToolset:
    catalog: CatalogTools
    orders: OrderTools
    info: StoreInfoTools

    def specs(self, session_id: str) -> list[ToolSpec]:
        return [
            ToolSpec("search_products", "Busca produtos no catálogo com filtros. Use para preço, estoque, promoção e "
                     "para listar opções (ex.: violões até R$ 1.000).", _schema({
                         "query": {"type": "string", "description": "Termos: tipo, marca, modelo, característica"},
                         "category": {"type": "string", "description": "Categoria, ex.: Violões, Guitarras, Ukuleles"},
                         "min_price": {"type": "number"}, "max_price": {"type": "number"},
                         "include_unavailable": {"type": "boolean", "description": "Inclui esgotados e descontinuados"},
                     }, []), self.catalog.search_products),
            ToolSpec("get_product_details", "Detalha um produto pelo nome (preço, promoção, PIX, parcelas, estoque, "
                     "especificações e alternativas se indisponível).",
                     _schema({"product_name": {"type": "string"}}, ["product_name"]), self.catalog.get_product_details),
            ToolSpec("list_categories", "Lista as categorias de instrumentos que a loja vende.", _schema({}, []),
                     self.catalog.list_categories),
            ToolSpec("get_order_status", "Status, itens, rastreio e previsão de um pedido. Exige número e contato.",
                     _schema({"order_id": ORDER_ID, "email_or_phone": CONTACT}, ["order_id", "email_or_phone"]),
                     self.orders.get_order_status),
            ToolSpec("check_return_eligibility", "Calcula se um pedido pode ser devolvido ou trocado, com prazo e "
                     "condições. reason: regret (arrependimento), defect (defeito) ou preference (troca por gosto).",
                     _schema({"order_id": ORDER_ID, "email_or_phone": CONTACT,
                              "reason": {"type": "string", "enum": ["regret", "defect", "preference"]}},
                             ["order_id", "email_or_phone", "reason"]), self.orders.check_return_eligibility),
            ToolSpec("search_policies", "Busca no manual de políticas: troca, devolução, garantia, frete, pagamento, "
                     "parcelamento, promoções, privacidade.", _schema({"query": {"type": "string"}}, ["query"]),
                     self.info.search_policies),
            ToolSpec("get_store_info", "Endereço, telefone, e-mail, horário e se a loja está aberta agora.",
                     _schema({}, []), self.info.get_store_info),
            ToolSpec("calculate_payment_options", "Preço no PIX e opções de parcelamento sem juros para um valor.",
                     _schema({"amount_brl": {"type": "number"}, "has_active_promotion": {"type": "boolean"}},
                             ["amount_brl"]), self.info.calculate_payment_options),
            ToolSpec("request_human_handoff", "Encaminha à equipe: reclamação, cancelamento, caso fora do manual ou "
                     "cliente que pede um atendente.", _schema({
                         "reason": {"type": "string"}, "summary": {"type": "string"},
                         "customer_contact": {"type": "string"}}, ["reason", "summary"]),
                     lambda **kwargs: self.info.request_human_handoff(session_id, **kwargs)),
        ]
