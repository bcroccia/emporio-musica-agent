import { Badge } from '@oki/ui/assistant-elements/ui/badge.js';
import { MapPin } from 'lucide-react';
import type { CardOf } from '../../schemas/chat-response';
import { CardShell, FieldRow } from './CardShell';

export function StoreCard({ card }: { card: CardOf<'store'> }) {
  const hours = card.opening_hours;
  const status = card.now ? (
    <Badge variant={card.now.open ? 'default' : 'outline'}>{card.now.open ? 'Aberto agora' : 'Fechado agora'}</Badge>
  ) : null;
  return (
    <CardShell icon={MapPin} title={card.name} aside={status}>
      <dl className="flex flex-col gap-2">
        <FieldRow label="Endereço">{card.address}</FieldRow>
        <FieldRow label="Segunda a sexta">{hours.monday_to_friday}</FieldRow>
        <FieldRow label="Sábado">{hours.saturday}</FieldRow>
        <FieldRow label="Domingo e feriados">{hours.sunday_and_holidays}</FieldRow>
        <FieldRow label="WhatsApp">{card.phone_whatsapp}</FieldRow>
        <FieldRow label="E-mail">{card.email}</FieldRow>
      </dl>
      {card.now && !card.now.open && card.now.next_opening && (
        <p className="text-xs text-muted-foreground">Reabre em {card.now.next_opening}.</p>
      )}
    </CardShell>
  );
}
