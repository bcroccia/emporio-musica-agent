import { AgentChat } from '@oki/agent-chat';
import { TooltipProvider } from '@oki/ui/assistant-elements/ui/tooltip.js';
import { useMemo, useState } from 'react';
import { ChatApi } from '../api/ChatApi';
import { SUGGESTIONS } from '../constants/chat-copy';
import { EmporioChatRuntime } from '../runtime/EmporioChatRuntime';
import { CARD_REGISTRATIONS } from './card-registrations';
import { ChatEmptyState } from './ChatEmptyState';
import { ChatHeader } from './ChatHeader';

const newSessionId = (): string => `web-${crypto.randomUUID().replace(/-/g, '').slice(0, 24)}`;

export function ChatScreen() {
  const runtime = useMemo(() => new EmporioChatRuntime(new ChatApi()), []);
  const [sessionId, setSessionId] = useState(newSessionId);
  return (
    <TooltipProvider delayDuration={150}>
      <div className="mx-auto flex h-dvh max-w-3xl flex-col">
        <ChatHeader onReset={() => setSessionId(newSessionId())} />
        <AgentChat
          key={sessionId}
          runtime={runtime}
          threadId={sessionId}
          components={CARD_REGISTRATIONS}
          suggestions={SUGGESTIONS.map((text) => ({ title: text, message: text }))}
          labels={{
            empty: <ChatEmptyState />,
            placeholder: 'Pergunte sobre preço, estoque, pedido ou trocas',
            submit: 'Enviar',
            cancel: 'Parar',
            suggestions: 'Sugestões de pergunta',
          }}
          className="min-h-0 flex-1 px-4 pb-4"
        />
      </div>
    </TooltipProvider>
  );
}
