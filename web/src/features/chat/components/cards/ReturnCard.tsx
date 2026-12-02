import { Badge } from '@oki/ui/assistant-elements/ui/badge.js';
import { Undo2 } from 'lucide-react';
import type { CardOf } from '../../schemas/chat-response';
import { formatIsoDate } from '../../utils/format';
import { CardShell, FieldRow } from './CardShell';

export function ReturnCard({ card }: { card: CardOf<'return'> }) {
  const conditions = card.conditions ?? [];
  return (
    <CardShell
      icon={Undo2}
      title={`Troca ou devolução do pedido nº ${card.order_id}`}
      aside={<Badge variant={card.eligible ? 'default' : 'outline'} className={card.eligible ? '' : 'text-destructive'}>{card.eligible ? 'Elegível' : 'Fora do prazo ou das condições'}</Badge>}
    >
      <p className="text-sm">{card.explanation}</p>
      <dl className="flex flex-col gap-2">
        {card.deadline && <FieldRow label="Prazo até">{formatIsoDate(card.deadline)}</FieldRow>}
        {card.policy_section && <FieldRow label="Política">Seção {card.policy_section}</FieldRow>}
      </dl>
      {conditions.length > 0 && (
        <ul className="list-disc space-y-1 pl-4 text-xs text-muted-foreground">
          {conditions.map((condition) => (
            <li key={condition}>{condition}</li>
          ))}
        </ul>
      )}
    </CardShell>
  );
}
