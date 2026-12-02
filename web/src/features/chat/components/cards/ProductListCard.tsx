import { Store } from 'lucide-react';
import type { CardOf } from '../../schemas/chat-response';
import { CardShell } from './CardShell';
import { ProductCard } from './ProductCard';

export function ProductListCard({ card }: { card: CardOf<'product_list'> }) {
  const shown = card.products.length;
  return (
    <CardShell icon={Store} title="Do catálogo" aside={<span className="text-xs text-muted-foreground">{shown} de {card.total_matches}</span>}>
      <div className="grid gap-3 sm:grid-cols-2">
        {card.products.map((product) => (
          <ProductCard key={product.product_id} product={product} />
        ))}
      </div>
      <p className="text-xs text-muted-foreground">Fotos ilustrativas, sem o modelo exato. Passe o cursor ou toque na foto para ver o crédito.</p>
    </CardShell>
  );
}

export function SingleProductCard({ card }: { card: CardOf<'product'> }) {
  return (
    <CardShell icon={Store} title="Produto">
      <ProductCard product={card.product} />
    </CardShell>
  );
}
