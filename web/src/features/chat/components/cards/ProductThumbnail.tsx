import { Avatar, AvatarFallback, AvatarImage } from '@oki/ui/assistant-elements/ui/avatar.js';
import { Tooltip, TooltipContent, TooltipTrigger } from '@oki/ui/assistant-elements/ui/tooltip.js';
import { Guitar } from 'lucide-react';
import type { Product } from '../../schemas/chat-response';

export function ProductThumbnail({ product }: { product: Product }) {
  const photo = product.photo;
  const image = (
    <Avatar className="size-20 shrink-0 rounded-xl border bg-muted">
      {photo && <AvatarImage src={photo.url} alt={`Foto ilustrativa: ${product.name}`} className="object-cover" />}
      <AvatarFallback className="rounded-xl">
        <Guitar className="size-6 text-muted-foreground" aria-hidden="true" />
      </AvatarFallback>
    </Avatar>
  );
  if (!photo) return image;
  const credit = [photo.author, photo.license].filter(Boolean).join(' · ');
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <button type="button" className="rounded-xl outline-none focus-visible:ring-2 focus-visible:ring-ring" aria-label="Crédito da foto">
          {image}
        </button>
      </TooltipTrigger>
      <TooltipContent>Foto ilustrativa, não mostra o modelo exato. {credit}</TooltipContent>
    </Tooltip>
  );
}
