import { Badge } from '@oki/ui/assistant-elements/ui/badge.js';
import { QrCode } from 'lucide-react';
import type { CardOf } from '../../schemas/chat-response';
import { formatBrl } from '../../utils/format';
import { CardShell, FieldRow } from './CardShell';

export function PaymentCard({ card }: { card: CardOf<'payment'> }) {
  const options = card.card_options ?? [];
  return (
    <CardShell icon={QrCode} title={`Formas de pagamento para ${formatBrl(card.amount_brl)}`}>
      <dl className="flex flex-col gap-2">
        {card.pix_brl != null && (
          <FieldRow label="PIX">
            <span className="mr-2">{formatBrl(card.pix_brl)}</span>
            <Badge variant="secondary">5% de desconto</Badge>
          </FieldRow>
        )}
        {card.boleto && <FieldRow label="Boleto">{card.boleto}</FieldRow>}
      </dl>
      {options.length > 0 && (
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
          {options.map((option) => (
            <p key={option.installments} className="rounded-lg border px-3 py-2 text-xs">
              <span className="font-semibold">{option.installments}x</span> de {formatBrl(option.installment_brl)}
            </p>
          ))}
        </div>
      )}
    </CardShell>
  );
}
