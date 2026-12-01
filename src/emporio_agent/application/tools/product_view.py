"""Como um produto é apresentado às ferramentas: preço com promoção, PIX, parcelas e disponibilidade."""
from __future__ import annotations

from emporio_agent.application.ports import CatalogRepository
from emporio_agent.domain.models import Product, ProductStatus
from emporio_agent.domain.pricing import quote

LOW_STOCK_THRESHOLD = 3


def availability(product: Product) -> str:
    if product.status is ProductStatus.DISCONTINUED:
        return "discontinued"
    if product.status is ProductStatus.COMING_SOON:
        return "coming_soon"
    if product.stock_quantity <= 0:
        return "out_of_stock"
    return "low_stock" if product.stock_quantity <= LOW_STOCK_THRESHOLD else "available"


def product_view(product: Product, catalog: CatalogRepository, detailed: bool = False) -> dict:
    promotion = catalog.active_promotion(product.product_id)
    price = quote(product, promotion)
    category = next((c.name for c in catalog.categories() if c.category_id == product.category_id), "")
    view = {
        "product_id": product.product_id, "name": product.name, "category": category,
        "availability": availability(product), "stock_quantity": product.stock_quantity,
        "list_price_brl": price.list_price, "final_price_brl": price.final_price,
        "active_promotion": ({"name": price.promotion_name, "discount_percent": price.discount_percent}
                             if price.promotion_name else None),
        "pix_price_brl": price.pix_price,
        "pix_note": "PIX não acumula com promoção" if price.promotion_name else "5% de desconto no PIX",
        "card": {"max_installments_no_interest": price.max_installments, "installment_brl": price.installment_value},
    }
    if detailed:
        view["description"] = product.description
        view["specs"] = product.specs
    return view
