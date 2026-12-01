"""Ferramentas de catálogo: buscar produtos com filtros e detalhar um produto pelo nome."""
from __future__ import annotations

from emporio_agent.application.ports import CatalogRepository
from emporio_agent.application.tools.product_view import product_view
from emporio_agent.domain.models import Product
from emporio_agent.domain.pricing import quote
from emporio_agent.domain.text_matching import stems

NAME_WEIGHT, CATEGORY_WEIGHT, BODY_WEIGHT = 3.0, 2.0, 1.0
DEFAULT_LIMIT = 8
ALTERNATIVE_PRICE_SPREAD = 0.4
MIN_NAME_MATCH = 0.5


class CatalogTools:
    def __init__(self, catalog: CatalogRepository) -> None:
        self._catalog = catalog
        self._category_names = {c.category_id: c.name for c in catalog.categories()}

    def list_categories(self) -> dict:
        return {"categories": [{"name": c.name, "description": c.description} for c in self._catalog.categories()],
                "note": "A loja vende só instrumentos; não vende cordas, cabos, palhetas, pedais, cases nem amplificadores."}

    def _score(self, product: Product, query: set[str]) -> float:
        if not query:
            return 1.0
        category = stems(self._category_names.get(product.category_id, ""))
        body = stems(product.description + " " + " ".join(product.specs.values()))
        name = stems(product.name)
        return sum(NAME_WEIGHT * (t in name) + CATEGORY_WEIGHT * (t in category) + BODY_WEIGHT * (t in body)
                   for t in query)

    def search_products(self, query: str = "", category: str = "", min_price: float | None = None,
                        max_price: float | None = None, include_unavailable: bool = False,
                        limit: int = DEFAULT_LIMIT) -> dict:
        wanted = stems(query)
        category_stems = stems(category)
        ranked: list[tuple[float, float, Product]] = []
        for product in self._catalog.products():
            if category_stems and not category_stems & stems(self._category_names.get(product.category_id, "")):
                continue
            final = quote(product, self._catalog.active_promotion(product.product_id)).final_price
            if (min_price is not None and final < min_price) or (max_price is not None and final > max_price):
                continue
            score = self._score(product, wanted)
            if score > 0:
                ranked.append((score, final, product))
        ranked.sort(key=lambda item: (-item[0], item[1]))
        sellable = [p for _, _, p in ranked if p.is_sellable]
        unavailable = [p for _, _, p in ranked if not p.is_sellable]
        shown = (sellable + unavailable) if include_unavailable else sellable
        return {"results": [product_view(p, self._catalog) for p in shown[:limit]],
                "total_matches": len(shown),
                "unavailable_matches": [{"name": p.name, "status": p.status.value, "stock": p.stock_quantity}
                                        for p in unavailable][:5]}

    def _best_by_name(self, name: str) -> tuple[Product | None, list[Product]]:
        wanted = stems(name)
        scored = []
        for product in self._catalog.products():
            hits = len(wanted & stems(product.name))
            if wanted and hits / len(wanted) >= MIN_NAME_MATCH:
                scored.append((hits / len(wanted), -len(product.name), product))
        scored.sort(key=lambda item: (-item[0], -item[1]))
        products = [item[2] for item in scored]
        return (products[0] if products else None), products[1:4]

    def _alternatives(self, product: Product) -> list[dict]:
        low, high = product.price_brl * (1 - ALTERNATIVE_PRICE_SPREAD), product.price_brl * (1 + ALTERNATIVE_PRICE_SPREAD)
        similar = [p for p in self._catalog.products() if p.category_id == product.category_id and p.is_sellable
                   and p.product_id != product.product_id and low <= p.price_brl <= high]
        similar.sort(key=lambda p: abs(p.price_brl - product.price_brl))
        return [product_view(p, self._catalog) for p in similar[:3]]

    def get_product_details(self, product_name: str) -> dict:
        best, others = self._best_by_name(product_name)
        if best is None:
            return {"found": False, "message": f"Nenhum produto do catálogo corresponde a '{product_name}'."}
        result = {"found": True, "product": product_view(best, self._catalog, detailed=True),
                  "other_close_matches": [p.name for p in others]}
        if not best.is_sellable:
            result["alternatives"] = self._alternatives(best)
        return result
