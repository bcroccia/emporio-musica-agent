import type { LucideIcon } from 'lucide-react';
import type { ReactNode } from 'react';

interface CardShellProps {
  icon: LucideIcon;
  title: string;
  aside?: ReactNode;
  children: ReactNode;
}

export function CardShell({ icon: Icon, title, aside, children }: CardShellProps) {
  return (
    <section className="animate-card-enter flex w-full flex-col gap-3">
      <header className="flex items-center gap-3">
        <span className="flex size-8 shrink-0 items-center justify-center rounded-lg bg-muted text-muted-foreground">
          <Icon className="size-4" aria-hidden="true" />
        </span>
        <h3 className="min-w-0 flex-1 text-base font-semibold">{title}</h3>
        {aside}
      </header>
      {children}
    </section>
  );
}

export function FieldRow({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex items-baseline justify-between gap-4 border-t pt-2 text-sm first:border-t-0 first:pt-0">
      <dt className="shrink-0 text-muted-foreground">{label}</dt>
      <dd className="min-w-0 text-right font-medium">{children}</dd>
    </div>
  );
}
