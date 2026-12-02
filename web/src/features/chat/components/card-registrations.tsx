import type { GenerativeComponentProps, GenerativeRegistration } from '@oki/agent-chat';
import { CARD_LABELS } from '../constants/chat-copy';
import { cardSchema, type ChatCard } from '../schemas/chat-response';
import { CustomerCard, OrderCard, VerificationFailedCard } from './cards/OrderCards';
import { PaymentCard } from './cards/PaymentCard';
import { ProductListCard, SingleProductCard } from './cards/ProductListCard';
import { ReturnCard } from './cards/ReturnCard';
import { StoreCard } from './cards/StoreCard';

type CardView = (card: ChatCard) => React.JSX.Element;

const VIEWS: Record<ChatCard['type'], CardView> = {
  product_list: (card) => <ProductListCard card={card as never} />,
  product: (card) => <SingleProductCard card={card as never} />,
  customer: (card) => <CustomerCard card={card as never} />,
  verification_failed: () => <VerificationFailedCard />,
  order: (card) => <OrderCard card={card as never} />,
  return: (card) => <ReturnCard card={card as never} />,
  payment: (card) => <PaymentCard card={card as never} />,
  store: (card) => <StoreCard card={card as never} />,
};

function makeRender(type: ChatCard['type']) {
  return function RenderCard({ args }: GenerativeComponentProps) {
    const parsed = cardSchema.safeParse(args);
    return parsed.success && parsed.data.type === type ? VIEWS[type](parsed.data) : null;
  };
}

export const CARD_REGISTRATIONS: readonly GenerativeRegistration[] = (Object.keys(CARD_LABELS) as ChatCard['type'][]).map((type) => ({
  name: CARD_LABELS[type],
  description: `Cartão de ${type}`,
  parameters: { type: 'object' },
  render: makeRender(type),
}));
