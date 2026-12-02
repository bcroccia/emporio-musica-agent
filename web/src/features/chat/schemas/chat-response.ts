import { z } from 'zod';

const photoSchema = z.object({
  url: z.string(),
  title: z.string().nullish(),
  author: z.string().nullish(),
  license: z.string().nullish(),
  source: z.string().nullish(),
  illustrative: z.boolean().nullish(),
});

export const productSchema = z.object({
  product_id: z.number(),
  name: z.string(),
  category: z.string().nullish(),
  availability: z.string().nullish(),
  stock_quantity: z.number().nullish(),
  list_price_brl: z.number().nullish(),
  final_price_brl: z.number().nullish(),
  active_promotion: z.unknown().optional(),
  pix_price_brl: z.number().nullish(),
  pix_note: z.string().nullish(),
  card: z.object({ max_installments_no_interest: z.number(), installment_brl: z.number() }).nullish(),
  description: z.string().nullish(),
  specs: z.unknown().optional(),
  photo: photoSchema.nullish(),
});

const orderItemSchema = z.object({ product: z.string(), quantity: z.number() });

export const cardSchema = z.discriminatedUnion('type', [
  z.object({ type: z.literal('product_list'), total_matches: z.number(), products: z.array(productSchema) }),
  z.object({ type: z.literal('product'), product: productSchema }),
  z.object({
    type: z.literal('customer'),
    first_name: z.string().nullish(),
    verified_by: z.string().nullish(),
    order_id: z.number().nullish(),
  }),
  z.object({ type: z.literal('verification_failed') }),
  z.object({
    type: z.literal('order'),
    order_id: z.number(),
    status: z.string(),
    status_label: z.string(),
    order_date: z.string(),
    items: z.array(orderItemSchema),
    total_brl: z.number(),
    payment: z.string().nullish(),
    tracking_code: z.string().nullish(),
    estimated_delivery: z.string().nullish(),
  }),
  z.object({
    type: z.literal('return'),
    order_id: z.number(),
    reason: z.string().nullish(),
    eligible: z.boolean(),
    policy_section: z.string().nullish(),
    explanation: z.string(),
    deadline: z.string().nullish(),
    conditions: z.array(z.string()).nullish(),
    today: z.string().nullish(),
  }),
  z.object({
    type: z.literal('payment'),
    amount_brl: z.number(),
    pix_brl: z.number().nullish(),
    card_options: z.array(z.object({ installments: z.number(), installment_brl: z.number() })).nullish(),
    split_payment_allowed: z.boolean().nullish(),
    boleto: z.string().nullish(),
  }),
  z.object({
    type: z.literal('store'),
    name: z.string(),
    address: z.string(),
    phone_whatsapp: z.string(),
    email: z.string(),
    opening_hours: z.object({
      monday_to_friday: z.string(),
      saturday: z.string(),
      sunday_and_holidays: z.string(),
      note: z.string().nullish(),
    }),
    now: z
      .object({ open: z.boolean(), local_time: z.string().nullish(), next_opening: z.string().nullish() })
      .nullish(),
  }),
]);

export const chatResponseSchema = z.object({
  reply: z.string(),
  tools_used: z.array(z.string()),
  degraded: z.boolean(),
  cards: z.array(cardSchema.or(z.object({ type: z.string() }).transform(() => null))).transform((list) =>
    list.filter((card): card is z.infer<typeof cardSchema> => card !== null),
  ),
});

export type Product = z.infer<typeof productSchema>;
export type ChatCard = z.infer<typeof cardSchema>;
export type CardOf<T extends ChatCard['type']> = Extract<ChatCard, { type: T }>;
export type ChatResponse = z.infer<typeof chatResponseSchema>;
