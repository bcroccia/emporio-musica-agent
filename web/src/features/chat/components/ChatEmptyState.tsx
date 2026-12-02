export function ChatEmptyState() {
  return (
    <div className="flex flex-col items-center gap-2 px-4 py-16 text-center">
      <h2 className="text-xl font-semibold">Olá, eu sou o Tom.</h2>
      <p className="max-w-sm text-sm text-muted-foreground">
        Consulto preço, estoque, pedidos, trocas e horário da loja. Escolha um atalho ou escreva a sua pergunta.
      </p>
    </div>
  );
}
