import { chatResponseSchema, type ChatResponse } from '../schemas/chat-response';

export class ChatApiError extends Error {
  constructor(message: string, readonly status: number | null) {
    super(message);
    this.name = 'ChatApiError';
  }
}

export class ChatApi {
  constructor(private readonly baseUrl: string = '') {}

  async send(sessionId: string, message: string, signal?: AbortSignal): Promise<ChatResponse> {
    const response = await this.post(sessionId, message, signal);
    if (!response.ok) throw new ChatApiError(await this.describeFailure(response), response.status);
    const parsed = chatResponseSchema.safeParse(await response.json());
    if (!parsed.success) throw new ChatApiError('A resposta do servidor veio em um formato inesperado.', response.status);
    return parsed.data;
  }

  private async post(sessionId: string, message: string, signal?: AbortSignal): Promise<Response> {
    try {
      return await fetch(`${this.baseUrl}/api/chat`, {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, message }),
        ...(signal ? { signal } : {}),
      });
    } catch (cause) {
      if (signal?.aborted) throw cause;
      throw new ChatApiError('Não foi possível falar com o servidor de atendimento. Verifique se ele está em execução.', null);
    }
  }

  private async describeFailure(response: Response): Promise<string> {
    const body: unknown = await response.json().catch(() => null);
    const detail = typeof body === 'object' && body !== null && 'detail' in body ? body.detail : null;
    const reason = typeof detail === 'string' ? detail : `erro ${response.status}`;
    return `O atendimento não conseguiu responder (${reason}).`;
  }
}
