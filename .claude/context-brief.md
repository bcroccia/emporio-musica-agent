# Resumo de contexto: agente de atendimento da Empório da Música

## Objetivo
Desafio técnico de AI Engineer (Artefact). Prototipar, em Python, um agente de mensagens de texto que
atenda clientes da Empório da Música (Campo Grande/MS): persona da loja, decisão entre consultar dados
(catálogo, estoque, preço, promoção, pedido) e consultar políticas (troca, horário, pagamento, frete),
e tratamento do que foge ao escopo. Entregáveis: repositório Git público com histórico real, README
com decisões e limitações, de 3 a 5 conversas de exemplo, uma delas não trivial.

## Restrições
- Python como linguagem principal (única restrição obrigatória do enunciado).
- O modelo roda pela assinatura da Brunna via Claude Agent SDK, sem chave de API (pedido dela em 01/12/2026).
- Leis 0 a 5 do `~/.claude/CLAUDE.md`: código em inglês, texto ao cliente em português culto, sem
  `any`, erros próprios, funções de até 50 linhas, arquivos pequenos e nomeados pelo que fazem.
- LEI Nº 5: contexto antes de decidir, camadas sem ciclo, Conventional Commits, agente cliente
  separado validando em laço, tela passando pelo designer e pela prévia no computador e no celular.
- Dados são um retrato de março de 2026 (último pedido em 22/03/2026): a "data de hoje" da loja é
  configurável, para que prazos de troca e pedidos pendentes façam sentido.

## Módulos tocados
Repositório novo. Camadas, de dentro para fora:
- `domain`: modelos e regras puras (preço com promoção e PIX, parcelamento, elegibilidade de troca,
  horário de funcionamento). Não importa nada das outras camadas.
- `application`: portas (interfaces), serviço de ferramentas da loja, persona e serviço de conversa.
- `infrastructure`: repositório de catálogo em CSV, recuperação das políticas a partir do PDF (seções e
  BM25), histórico em SQLite e o runtime do Claude Agent SDK com as ferramentas em MCP no processo.
- `api`: raiz de composição, CLI e HTTP (FastAPI), com a interface web servida por ele.

## Decisões em aberto
- Recuperação das políticas: o manual tem 8 páginas (cerca de 3 mil tokens). Caberia inteiro no prompt,
  mas a ferramenta de busca por seção deixa o "quando consultar política" explícito, cita a seção e escala
  para um manual maior. Decisão: ferramenta com BM25 por seção, sem embeddings.
- Divergências no material da loja (WhatsApp em dois números, e-mail com acento, regra de parcelamento da
  tabela contra a da seção 3.1, total de pedidos que não fecha com os itens, descrição trocada no
  produto 144): tratar no dado curado e documentar no README.
- Verificação de identidade antes de mostrar pedido (LGPD, seção 9): número do pedido mais e-mail ou
  telefone do cliente.
- Interface: CLI e HTTP primeiro; a interface web passa pelo Figma, com três direções, antes do código.
