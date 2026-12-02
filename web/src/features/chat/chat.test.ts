import { describe, expect, it, vi } from 'vitest';
import { ChatApi, ChatApiError } from './api/ChatApi';
import { chatResponseSchema } from './schemas/chat-response';
import { EmporioChatRuntime } from './runtime/EmporioChatRuntime';
import { formatBrl, toPlainText } from './utils/format';

const storeCard = {
  type: 'store', name: 'Empório da Música', address: 'Rua 14 de Maio, 3200', phone_whatsapp: '(67) 3341-4444',
  email: 'contato@emporiodamusica.com.br',
  opening_hours: { monday_to_friday: '09:00 às 18:00', saturday: '09:00 às 13:00', sunday_and_holidays: 'fechado' },
};

describe('chat response', () => {
  it('descarta cartão de tipo desconhecido sem derrubar a resposta', () => {
    const parsed = chatResponseSchema.parse({ reply: 'Olá', tools_used: [], degraded: false, cards: [{ type: 'novo' }, storeCard] });
    expect(parsed.cards).toHaveLength(1);
  });

  it('formata moeda e remove Markdown', () => {
    expect(formatBrl(429.9)).toContain('429,90');
    expect(toPlainText('**Nylon**\n- Tagima')).toBe('Nylon\n• Tagima');
  });
});

describe('ChatApi', () => {
  it('explica a causa quando o servidor responde com erro', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify({ detail: 'mensagem vazia' }), { status: 422 })));
    await expect(new ChatApi().send('s1', 'x')).rejects.toThrow(/mensagem vazia/);
  });

  it('avisa quando o servidor está fora do ar', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => { throw new TypeError('fail'); }));
    await expect(new ChatApi().send('s1', 'x')).rejects.toBeInstanceOf(ChatApiError);
  });
});

describe('EmporioChatRuntime', () => {
  it('emite a resposta e depois um evento de ferramenta por cartão', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify({ reply: 'Abrimos às 9h.', tools_used: ['get_store_info'], degraded: false, cards: [storeCard] }))));
    const events: string[] = [];
    for await (const event of new EmporioChatRuntime(new ChatApi()).send({ threadId: 's1', text: 'horário' })) events.push(event.type);
    expect(events[0]).toBe('run.started');
    expect(events).toContain('tool.start');
    expect(events.at(-1)).toBe('run.finished');
  });
});
