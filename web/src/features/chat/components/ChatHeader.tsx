import { Button } from '@oki/ui/assistant-elements/ui/button.js';
import { Badge } from '@oki/ui/assistant-elements/ui/badge.js';
import { Music, RotateCcw } from 'lucide-react';

export function ChatHeader({ onReset }: { onReset: () => void }) {
  return (
    <header className="flex items-center gap-3 border-b bg-background/85 px-4 py-3 backdrop-blur-md">
      <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-primary text-primary-foreground">
        <Music className="size-5" aria-hidden="true" />
      </span>
      <div className="min-w-0 flex-1">
        <h1 className="truncate text-base font-semibold leading-5">Empório da Música</h1>
        <p className="truncate text-xs text-muted-foreground">Tom, assistente virtual</p>
      </div>
      <Badge variant="secondary" className="hidden rounded-full sm:inline-flex">Seg a sex, 9h às 18h · Sáb, 9h às 13h</Badge>
      <Button type="button" variant="outline" size="sm" className="rounded-full" aria-label="Nova conversa" onClick={onReset}>
        <RotateCcw className="size-4" aria-hidden="true" />
        <span className="hidden sm:inline">Nova conversa</span>
      </Button>
    </header>
  );
}
