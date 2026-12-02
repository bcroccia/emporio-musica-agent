import type { ChatCard } from '../schemas/chat-response';

export const SUGGESTIONS = [
  'Violões até R$ 1.000',
  'Status do pedido',
  'Trocas e devoluções',
  'Horário e endereço',
] as const;

export const SUGGESTION_MESSAGES: Record<string, string> = {
  'Violões até R$ 1.000': 'Quais violões vocês têm até R$ 1.000?',
  'Status do pedido': 'Quero saber o status do meu pedido.',
  'Trocas e devoluções': 'Como funcionam as trocas e devoluções?',
  'Horário e endereço': 'Qual o horário e o endereço da loja?',
};

/** O pacote desenha o nome da ferramenta como rótulo da linha; o mesmo nome registra o cartão. */
export const CARD_LABELS: Record<ChatCard['type'], string> = {
  product_list: 'Consultou o catálogo',
  product: 'Consultou o produto',
  customer: 'Verificou a identidade',
  verification_failed: 'Verificou a identidade do cliente',
  order: 'Consultou o pedido',
  return: 'Conferiu a política de troca',
  payment: 'Calculou as formas de pagamento',
  store: 'Consultou os dados da loja',
};

export const SESSION_KEY = 'emporio-chat-session';
