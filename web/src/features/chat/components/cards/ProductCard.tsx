import { Badge } from '@oki/ui/assistant-elements/ui/badge.js';
import type { Product } from '../../schemas/chat-response';
import { formatBrl } from '../../utils/format';
import { ProductThumbnail } from './ProductThumbnail';

const LOW_STOCK_LIMIT = 5;

function stockLabel(product: Product): { text: string; tone: 'secondary' | 'outline' | 'destructive' } {
  if (product.availability !== 'available') return { text: 'Indisponível', tone: 'destructive' };
  const quantity = product.stock_quantity ?? 0;
  return quantity > 0 && quantity <= LOW_STOCK_LIMIT
    ? { text: `Últimas ${quantity} unidades`, tone: 'outline' }
    : { text: 'Em estoque', tone: 'secondary' };
}

export function ProductCard({ product }: { product: Product }) {
  const stock = stockLabel(product);
  const hasDiscount = product.list_price_brl != null && product.final_price_brl != null && product.final_price_brl < product.list_price_brl;
  return (
    <article className="flex min-w-0 gap-3 rounded-xl border bg-card p-3 transition-colors hover:bg-muted/50">
      <ProductThumbnail product={product} />
      <div className="flex min-w-0 flex-1 flex-col gap-1">
        <h4 className="text-sm font-semibold leading-5">{product.name}</h4>
        {product.description && <p className="text-xs text-muted-foreground">{product.description}</p>}
        <p className="flex flex-wrap items-baseline gap-2">
          {product.final_price_brl != null && <span className="text-base font-semibold">{formatBrl(product.final_price_brl)}</span>}
          {hasDiscount && product.list_price_brl != null && (
            <span className="text-xs text-muted-foreground line-through">{formatBrl(product.list_price_brl)}</span>
          )}
        </p>
        <p className="text-xs text-muted-foreground">
          {product.pix_price_brl != null && <>PIX {formatBrl(product.pix_price_brl)}</>}
          {product.card && <> · {product.card.max_installments_no_interest}x de {formatBrl(product.card.installment_brl)}</>}
        </p>
        <div className="flex flex-wrap gap-1">
          <Badge variant={stock.tone} className={stock.tone === 'destructive' ? 'bg-transparent text-destructive' : ''}>{stock.text}</Badge>
          {Boolean(product.active_promotion) && <Badge variant="default">Promoção</Badge>}
        </div>
      </div>
    </article>
  );
}
