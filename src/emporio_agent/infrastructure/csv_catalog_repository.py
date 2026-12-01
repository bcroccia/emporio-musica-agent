"""Catálogo, clientes, pedidos e promoções lidos dos CSV da loja, validados uma vez na carga.

Tratamento do dado: preço e quantidade convertidos para número, `specs` de JSON para dicionário, data
ISO para `date`, campos vazios para None, itens agrupados por pedido. Linha inválida derruba a carga com
o nome do arquivo e a linha, em vez de virar resposta errada para o cliente.
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Callable, TypeVar

from emporio_agent.domain.models import (Category, Customer, Order, OrderItem, OrderStatus, Product,
                                         ProductStatus, Promotion)
from emporio_agent.domain.text_matching import digits, normalize


T = TypeVar("T")


class CatalogDataError(ValueError):
    """CSV ausente ou com linha fora do formato esperado."""


def _rows(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        raise CatalogDataError(f"Arquivo não encontrado: {path}")
    with path.open(encoding="utf-8", newline="") as handle:
        return [{k.strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(handle)]


def _optional_date(value: str) -> date | None:
    return date.fromisoformat(value) if value else None


def _parse(path: Path, builder: Callable[[dict[str, str]], T]) -> list[T]:
    items: list[T] = []
    for line, row in enumerate(_rows(path), start=2):
        try:
            items.append(builder(row))
        except (KeyError, ValueError, json.JSONDecodeError) as error:
            raise CatalogDataError(f"{path.name}, linha {line}: {error}") from error
    return items


def _build_product(row: dict[str, str]) -> Product:
    specs = json.loads(row["specs"]) if row["specs"] else {}
    return Product(int(row["product_id"]), row["name"], int(row["category_id"]), row["description"],
                   float(row["price_brl"]), int(row["stock_quantity"]), ProductStatus(row["status"]),
                   {str(k): str(v) for k, v in specs.items()})


def _build_order(row: dict[str, str]) -> Order:
    return Order(int(row["order_id"]), int(row["customer_id"]), date.fromisoformat(row["order_date"]),
                 OrderStatus(row["status"]), float(row["total_brl"]), row["payment_method"],
                 row["tracking_code"] or None, _optional_date(row["estimated_delivery"]), row["notes"] or None)


class CsvCatalogRepository:
    def __init__(self, data_dir: Path) -> None:
        self._categories = _parse(data_dir / "categories.csv",
                                  lambda r: Category(int(r["category_id"]), r["name"], r["description"]))
        self._products = {p.product_id: p for p in _parse(data_dir / "products.csv", _build_product)}
        self._customers = {c.customer_id: c for c in _parse(
            data_dir / "customers.csv", lambda r: Customer(int(r["customer_id"]), r["name"], r["phone"], r["email"], r["city"]))}
        promotions = _parse(data_dir / "promotions.csv", lambda r: Promotion(
            int(r["promotion_id"]), int(r["product_id"]), float(r["discount_percent"]), r["description"], r["is_active"] == "1"))
        # Há produto com duas promoções no histórico; vale só a ativa (e, se houver duas, a de maior desconto).
        self._active_promotions: dict[int, Promotion] = {}
        for promo in sorted((p for p in promotions if p.is_active), key=lambda p: p.discount_percent):
            self._active_promotions[promo.product_id] = promo
        self._orders = self._load_orders(data_dir)

    def _load_orders(self, data_dir: Path) -> dict[int, Order]:
        items: dict[int, list[OrderItem]] = defaultdict(list)
        for row in _rows(data_dir / "order_items.csv"):
            items[int(row["order_id"])].append(OrderItem(int(row["product_id"]), int(row["quantity"])))
        orders = _parse(data_dir / "orders.csv", _build_order)
        return {o.order_id: Order(**{**o.__dict__, "items": tuple(items.get(o.order_id, ()))}) for o in orders}

    def categories(self) -> list[Category]:
        return list(self._categories)

    def products(self) -> list[Product]:
        return list(self._products.values())

    def product_by_id(self, product_id: int) -> Product | None:
        return self._products.get(product_id)

    def active_promotion(self, product_id: int) -> Promotion | None:
        return self._active_promotions.get(product_id)

    def order_by_id(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)

    def customer_by_id(self, customer_id: int) -> Customer | None:
        return self._customers.get(customer_id)

    def orders_by_customer(self, customer_id: int) -> list[Order]:
        return sorted((o for o in self._orders.values() if o.customer_id == customer_id), key=lambda o: o.order_date)

    def find_customer(self, email_or_phone: str) -> Customer | None:
        wanted = email_or_phone.strip()
        for customer in self._customers.values():
            if "@" in wanted and normalize(customer.email) == normalize(wanted):
                return customer
            if "@" not in wanted and len(digits(wanted)) >= 8 and digits(customer.phone).endswith(digits(wanted)[-8:]):
                return customer
        return None
