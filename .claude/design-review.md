# Revisão de design do chat web

O script das três direções está em `.claude/design/figma-three-directions.md`; o MCP do Figma parou no limite do plano Starter em 01/12/2026, então a escolha foi feita sobre o roteiro.

## Direção 1: Balcão
Uma coluna central, resposta sem balão, mensagem da pessoa em pílula, produtos em lista densa.

## Direção 2: Vitrine
Trilho lateral com dados da loja e atalhos, produtos em cartões.

## Direção 3: Noturno
Tema escuro com vidro e acento ciano, cartões empilhados.

## Escolhida
Direção 1, Balcão. Ela cabe em 375 pixels sem perder informação, usa os componentes `@oki/agent-chat` (conversa, compositor, linha de ferramenta, sugestões, cartão generativo) e deixa a foto do produto à esquerda do cartão. O tema escuro vem do esquema de cores do sistema.

## Antes e depois
Antes: só terminal e API, sem interface. Depois: tela web em `web/`, com miniaturas das fotos ilustrativas (crédito no cursor), cartões de produto, pedido, troca, pagamento, loja e recusa de verificação.
