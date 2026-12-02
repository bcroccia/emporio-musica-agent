import { Badge } from '@oki/ui/assistant-elements/ui/badge.js';
import { PackageCheck, ShieldCheck, ShieldX } from 'lucide-react';
import type { CardOf } from '../../schemas/chat-response';
import { formatBrl, formatIsoDate } from '../../utils/format';
import { CardShell, FieldRow } from './CardShell';

export function OrderCard({ card }: { card: CardOf<'order'> }) {
  return (
    <CardShell icon={PackageCheck} title={`Pedido nº ${card.order_id}`} aside={<Badge variant="secondary">{card.status_label}</Badge>}>
      <dl className="flex flex-col gap-2">
        <FieldRow label="Data do pedido">{formatIsoDate(card.order_date)}</FieldRow>
        <FieldRow label="Itens">
          {card.items.map((item) => (
            <span key={item.product} className="block">{item.quantity}x {item.product}</span>
          ))}
        </FieldRow>
        <FieldRow label="Total">{formatBrl(card.total_brl)}</FieldRow>
        {card.payment && <FieldRow label="Pagamento">{card.payment}</FieldRow>}
        {card.tracking_code && <FieldRow label="Código de rastreio">{card.tracking_code}</FieldRow>}
        {card.estimated_delivery && <FieldRow label="Entrega prevista">{formatIsoDate(card.estimated_delivery)}</FieldRow>}
      </dl>
    </CardShell>
  );
}

export function CustomerCard({ card }: { card: CardOf<'customer'> }) {
  return (
    <CardShell icon={ShieldCheck} title="Identidade verificada" aside={<Badge variant="secondary">Dados protegidos</Badge>}>
      <p className="text-sm text-muted-foreground">
        {card.first_name ? `${card.first_name}, ` : ''}confirmamos o seu cadastro{card.verified_by ? ` pelo contato ${card.verified_by}` : ''}. Os dados de contato aparecem mascarados.
      </p>
    </CardShell>
  );
}

export function VerificationFailedCard() {
  return (
    <CardShell icon={ShieldX} title="Não foi possível verificar a identidade">
      <p className="text-sm text-muted-foreground">
        Por segurança e pela Lei Geral de Proteção de Dados, só mostramos dados de pedido ao titular. Confira o número do pedido e o e-mail ou o telefone do cadastro.
      </p>
    </CardShell>
  );
}
