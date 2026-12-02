import type { AgentChatRuntime, ChatEvent, ResolveApprovalInput, SendMessageInput } from '@oki/agent-chat';
import type { ChatApi } from '../api/ChatApi';
import { CARD_LABELS } from '../constants/chat-copy';
import type { ChatCard, ChatResponse } from '../schemas/chat-response';
import { toPlainText } from '../utils/format';

const REVEAL_CHUNK_CHARS = 6;
const REVEAL_DELAY_MS = 12;
const wait = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

/** Adaptador do contrato do pacote para a API REST do atendimento: a resposta chega inteira, a tela a revela aos poucos. */
export class EmporioChatRuntime implements AgentChatRuntime {
  readonly id = 'emporio-rest';
  private counter = 0;

  constructor(private readonly api: ChatApi) {}

  async *send(input: SendMessageInput, signal?: AbortSignal): AsyncIterable<ChatEvent> {
    yield { type: 'run.started' };
    const response = await this.api.send(input.threadId, input.text, signal);
    yield* this.replyEvents(response);
    for (const card of response.cards) yield* this.cardEvents(card);
    yield { type: 'run.finished' };
  }

  // eslint-disable-next-line require-yield -- o atendimento não pede aprovação humana
  async *resolveApproval(_input: ResolveApprovalInput): AsyncIterable<ChatEvent> {
    yield { type: 'run.finished' };
  }

  private async *replyEvents(response: ChatResponse): AsyncIterable<ChatEvent> {
    const messageId = this.nextId('reply');
    const text = toPlainText(response.reply);
    yield { type: 'message.start', messageId, role: 'assistant' };
    for (let index = 0; index < text.length; index += REVEAL_CHUNK_CHARS) {
      yield { type: 'message.delta', messageId, delta: text.slice(index, index + REVEAL_CHUNK_CHARS) };
      await wait(REVEAL_DELAY_MS);
    }
    yield { type: 'message.end', messageId };
  }

  private *cardEvents(card: ChatCard): Iterable<ChatEvent> {
    const toolCallId = this.nextId('card');
    yield { type: 'tool.start', toolCallId, toolName: CARD_LABELS[card.type] };
    yield { type: 'tool.args', toolCallId, delta: JSON.stringify(card) };
    yield { type: 'tool.end', toolCallId };
    yield { type: 'tool.result', toolCallId, content: card.type };
  }

  private nextId(prefix: string): string {
    this.counter += 1;
    return `${prefix}-${this.counter}`;
  }
}
