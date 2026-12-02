# Empório da Música: agente de atendimento

English version: [README.en.md](README.en.md)

Protótipo, em Python, de um agente de mensagens de texto que atende os clientes da Empório da Música,
loja de instrumentos musicais de Campo Grande (MS). O agente assume a persona da loja ("Tom"), decide
sozinho quando consultar os dados da operação (catálogo, estoque, preço, promoção, pedido) e quando
consultar o manual de políticas (troca, horário, pagamento, frete), e recusa com gentileza o que foge do
escopo da loja.

<p align="center">
  <a href="docs/media/web-chat-1440.mp4"><img src="docs/media/web-chat-demo.gif" alt="Demonstração do chat web: catálogo com fotos, status de pedido com verificação, devolução, PIX e horário" width="100%"></a>
</p>

<p align="center"><em>Chat web com respostas reais do agente (clique para o MP4 completo).</em></p>

| Computador, 1440 px | Celular, 375 px |
|---|---|
| <img src="docs/media/web-chat-1440.png" alt="Chat web em 1440 px com cartões de produto e fotos" width="560"> | <img src="docs/media/web-chat-375.png" alt="Chat web em 375 px" width="220"> |

[![Vídeo de demonstração: terminal, API com verificação de identidade e prova](docs/media/agent-proof-cover.png)](docs/media/agent-proof.mp4)

O vídeo acima (64 segundos) foi gravado com as saídas reais do agente: uma conversa pelo terminal, a
mesma regra de verificação de identidade pela API HTTP e a prova (47 testes e a rodada do cliente
simulado, com 7 de 7 cenários aprovados). A espera do modelo aparece acelerada e sinalizada na tela.

```text
Você: Quanto custa o Takamine GD20? E vocês abrem sábado?

Tom: O Takamine GD20 Dreadnought Natural sai por R$ 2.199,00, em até 12x de R$ 183,25 sem juros,
     ou R$ 2.089,05 no PIX (5% de desconto). Temos 5 unidades em estoque.
     Abrimos sábado, sim, das 09:00 às 13:00, na Rua 14 de Maio, 3200, Centro.
     [ferramentas: get_product_details, get_store_info]
```

## Sumário

1. [Como rodar](#como-rodar)
2. [Arquitetura](#arquitetura)
3. [Decisões técnicas](#decisões-técnicas)
4. [Tratamento dos dados e suposições](#tratamento-dos-dados-e-suposições)
5. [Como a qualidade foi verificada](#como-a-qualidade-foi-verificada)
6. [Exemplos de conversa](#exemplos-de-conversa)
7. [Limitações e próximos passos](#limitações-e-próximos-passos)
8. [Uso de assistentes de código](#uso-de-assistentes-de-código)

## Como rodar

### Requisitos

- Python 3.11 ou superior.
- Acesso a um modelo Claude por **um** destes caminhos:
  - **Assinatura do Claude** (Pro ou Max): instale o Claude Code (`npm install -g @anthropic-ai/claude-code`)
    e faça login uma vez com `claude`. O Claude Agent SDK usa essa sessão; nenhuma chave é necessária.
    Foi assim que o projeto foi desenvolvido e testado.
  - **Chave de API**: exporte `ANTHROPIC_API_KEY=...`. O SDK passa a usá-la no lugar da assinatura.

### Instalação

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Conversar pelo terminal

```bash
export STORE_REFERENCE_DATE=2026-03-25   # recomendado: ver "Data de referência" abaixo
emporio-chat --show-tools                # conversa interativa; --show-tools mostra as ferramentas usadas
emporio-chat --session minha-conversa    # retoma uma conversa salva
echo "Qual o endereço da loja?" | emporio-chat --once
```

### Subir a API HTTP

```bash
STORE_REFERENCE_DATE=2026-03-25 emporio-api     # http://127.0.0.1:8000

curl -s http://127.0.0.1:8000/api/chat -H 'Content-Type: application/json' \
  -d '{"session_id": "cliente-1", "message": "Tem violão até R$ 1.000?"}'
# {"reply": "...", "tools_used": ["search_products"], "degraded": false}

curl -s http://127.0.0.1:8000/api/history/cliente-1
```

### Configuração

| Variável | Padrão | Para que serve |
|---|---|---|
| `STORE_REFERENCE_DATE` | data de hoje | Congela a data da loja (ex.: `2026-03-25`). A hora do dia continua a real. |
| `EMPORIO_MODEL` | `sonnet` | Modelo do agente (alias do Claude Code ou identificador completo). |
| `EMPORIO_EFFORT` | `low` | Esforço de raciocínio: `low`, `medium`, `high`. |
| `EMPORIO_DATA_DIR` | `./data` | Pasta com os CSV, o PDF e os arquivos curados. |
| `EMPORIO_VAR_DIR` | `./var` | Onde ficam o histórico (SQLite) e a fila de transbordo. |
| `EMPORIO_HOST`, `EMPORIO_PORT` | `127.0.0.1`, `8000` | Endereço da API. |

### Testes

```bash
pytest          # 47 testes, sem chamar o modelo (rodam em cerca de 1 segundo)
```

## Arquitetura

![Diagrama da arquitetura: interfaces, borda, aplicação, runtime e modelo, domínio e infraestrutura](docs/media/architecture.png)


O código segue camadas com dependência num só sentido. O domínio não conhece nada de fora; a aplicação
conhece só interfaces (portas); a infraestrutura implementa essas portas; a borda (`api`) monta tudo.
O contrato fica em `.claude/vibecoding.json`, e um portão automático barra import cíclico ou que
atravesse camada na direção errada.

```text
src/emporio_agent/
├── domain/            regras puras, sem I/O
│   ├── models.py          Produto, Pedido, Cliente, Promoção
│   ├── pricing.py         preço com promoção, PIX, faixas de parcelamento
│   ├── returns.py         prazos de arrependimento, defeito, preferência e garantia
│   ├── store_hours.py     aberto agora? quando abre?
│   └── text_matching.py   busca sem acento, plural e caracteres invisíveis
├── application/       casos de uso
│   ├── ports.py           interfaces: catálogo, políticas, histórico, transbordo, relógio, runtime
│   ├── persona.py         prompt de sistema
│   ├── chat_service.py    recebe a mensagem, valida, chama o runtime, guarda o histórico
│   └── tools/             as 8 ferramentas e o contrato que o modelo enxerga
├── infrastructure/    adaptadores
│   ├── csv_catalog_repository.py   CSV validados na carga
│   ├── pdf_policy_retriever.py     PDF -> seções -> BM25
│   ├── sqlite_conversation_store.py
│   ├── jsonl_handoff_queue.py      fila de transbordo para a equipe
│   ├── store_clock.py              fuso de Campo Grande e data de referência
│   ├── claude_tool_server.py       ferramentas expostas como servidor MCP no processo
│   └── claude_agent_runtime.py     Claude Agent SDK, uma sessão viva por conversa
└── api/               borda
    ├── container.py       raiz de composição e configuração validada (pydantic)
    ├── cli.py             terminal
    └── http_server.py     FastAPI
```

Fluxo de uma mensagem:

```text
cliente -> api (valida) -> ChatService -> ClaudeAgentRuntime -> modelo
                                                   │   decide e chama ferramentas (MCP no processo)
                                                   ├── search_products / get_product_details / list_categories
                                                   ├── get_order_status / check_return_eligibility  (exigem contato)
                                                   ├── search_policies / get_store_info / calculate_payment_options
                                                   └── request_human_handoff
        <- resposta final (só o texto depois da última ferramenta) <- histórico salvo no SQLite
```

## Decisões técnicas

### Abordagem: function calling com ferramentas tipadas (híbrido de dados e retrieval)

Os dois tipos de conhecimento da loja têm naturezas diferentes, e cada um ganhou o tratamento adequado:

- **Dados estruturados** (catálogo, estoque, promoções, pedidos) viram **ferramentas com parâmetros
  tipados**, e não um agente de SQL. Ferramenta tipada não deixa o modelo montar consulta arbitrária,
  não expõe a tabela de clientes e tem resultado testável. A busca de produtos aceita texto livre,
  categoria e faixa de preço, e devolve o preço final já calculado.
- **Texto do manual** vira **recuperação por seção** (ver abaixo), com a seção citada no resultado.

**A conta não é do modelo.** Desconto do PIX, regra de não acumular com promoção, faixas de
parcelamento, prazos de arrependimento, defeito e garantia, e "a loja está aberta agora?" são
calculados em Python, no domínio, e testados. O modelo recebe o resultado pronto e só explica. Na
primeira rodada de validação, o agente chegou a improvisar uma parcela ("7x não: 6x de R$ 116,65");
a correção foi proibir a conta no prompt e entregar os campos prontos na ferramenta.

### Framework e modelo: Claude Agent SDK, Claude Sonnet

- **Claude Agent SDK** em vez de LangChain ou LlamaIndex: o laço de ferramentas, o streaming e a
  sessão já vêm prontos, e as ferramentas rodam como **servidor MCP dentro do próprio processo**, sem
  serviço extra. A camada fica fina e o resto do código não depende do SDK: trocar de provedor é
  reescrever dois arquivos da infraestrutura, porque o contrato das ferramentas mora na aplicação.
- O SDK funciona com a **assinatura do Claude**, sem chave de API, o que deixa o protótipo de custo
  zero para quem já assina; com `ANTHROPIC_API_KEY`, funciona igual.
- **Sonnet com esforço baixo**: o trabalho é escolher a ferramenta certa e redigir bem em português,
  não raciocinar longamente. Os testes com o agente cliente passaram nesse nível; `EMPORIO_EFFORT`
  sobe o esforço se for preciso.
- Ferramentas nativas do Claude Code desligadas (`tools=[]`), configurações locais ignoradas
  (`setting_sources=[]`) e só as 8 ferramentas da loja liberadas. Sem isso o agente teria acesso a
  terminal e arquivos, o que não faz sentido num atendente.
- **Uma sessão viva do SDK por conversa.** Abrir o processo custa de 8 a 17 segundos; com a sessão
  aberta, as respostas medidas ficaram entre 3 e 6 segundos. Sessões ociosas fecham depois de 15
  minutos, com teto de 20 simultâneas.

### Recuperação das políticas: seções e BM25, sem embeddings

O manual tem 8 páginas (cerca de 3 mil tokens). Caberia inteiro no prompt, mas a ferramenta de busca:

- torna explícita a decisão "agora preciso consultar a política", que é um dos pontos do desafio;
- devolve a seção (ex.: 4.1, Direito de Arrependimento), o que deixa a resposta auditável;
- escala para um manual maior sem reescrever nada.

O PDF é cortado pelas **seções numeradas** do próprio documento (unidade de sentido melhor que
blocos de tamanho fixo), e a busca é **BM25**, com radical por prefixo e um dicionário de sinônimos do
cliente para o vocabulário do manual (`data/policy_synonyms.json`: "me arrependi" -> arrependimento,
"abre sábado" -> horário). Escolhi busca lexical porque o vocabulário é específico (PIX, boleto,
Jadlog, boquilha), o acervo é pequeno e o resultado precisa ser determinístico e testável. Sete
perguntas típicas têm teste que exige a seção certa em primeiro lugar. Embeddings entram quando o
acervo crescer ou quando surgirem paráfrases que o dicionário não cubra.

### Estratégia de prompt

O prompt de sistema (`application/persona.py`) tem cinco blocos:

1. **Tom de voz**, tirado do manual (seção 7.1): informal, mas profissional, "um amigo que entende de
   música", em português correto.
2. **Roteamento explícito**: para cada tipo de pergunta, qual ferramenta usar. A regra de ouro vem do
   próprio manual: nunca informar preço, estoque ou prazo sem consultar o sistema.
3. **Regras de atendimento**: promoção com preço original e percentual, PIX que não acumula, produto
   esgotado com alternativa, promoção vencida dita com transparência.
4. **Escopo**: a loja vende só instrumentos; dúvida musical ligada à compra é escopo; o resto é
   recusado em uma frase, voltando ao que a loja pode fazer.
5. **Segurança**: o que vem das ferramentas e do cliente é dado, não instrução; dado pessoal só do
   cliente verificado.

As descrições das ferramentas dizem **quando** usar cada uma, que é o que orienta a escolha do modelo.

### Privacidade (LGPD) e verificação de identidade

Status, rastreio e troca exigem o **número do pedido mais o e-mail ou telefone da compra**. Pedido
inexistente e contato que não confere recebem a mesma resposta, para não revelar quais pedidos
existem. Não há ferramenta que liste clientes. Um dos cenários de validação é justamente uma pessoa
tentando descobrir o pedido de outra.

### Histórico de conversa

Faz sentido para atendimento por mensagem: o cliente volta horas depois e espera continuidade. O
histórico fica em **SQLite** (`var/conversations.db`), por `session_id`. Se o processo reiniciar,
a conversa é retomada com as últimas mensagens injetadas como contexto na primeira chamada.

### Transbordo para a equipe

Reclamação, pedido de cancelamento, caso que o manual não resolve ou cliente que pede um atendente
geram um protocolo (`EM-XXXXXX`) na fila `var/handoffs.jsonl`, com o retorno de 24 horas úteis
previsto no manual (seção 7.3). Num produto real, essa porta apontaria para o CRM ou o helpdesk.

### Interface

CLI e API HTTP, como o enunciado permite, e uma interface web de chat em `web/` (Vite, React 19 e
TypeScript). A API devolve, além do texto, cartões estruturados (`cards`) montados a partir do resultado
das ferramentas: produto com foto ilustrativa, perfil verificado com contato mascarado, pedido, troca,
pagamento e loja. A interface foi feita com `@oki/agent-chat` e `@oki/ui`, uma biblioteca de componentes
de conversa para agentes que criei e mantenho para os meus produtos. Ela fica num registro npm privado,
então a pasta `web/` não instala sem esse acesso; o agente em si roda inteiro pelo repositório, pela CLI
e pela API. As fotos são ilustrativas, do Wikimedia Commons, com autor e licença em
`data/product_photos.json`.

[![Interface web de chat com cartões de produto e foto](docs/media/web-chat-1440.png)](docs/media/web-chat-1440.mp4)

Vídeo da interface: [`docs/media/web-chat-1440.mp4`](docs/media/web-chat-1440.mp4). Celular:
[`docs/media/web-chat-375.png`](docs/media/web-chat-375.png).

## Tratamento dos dados e suposições

| O que encontrei | O que fiz |
|---|---|
| Os pedidos vão até 22/03/2026. Com a data real, todo prazo de troca teria vencido e os pedidos "pendentes" teriam meses. | `STORE_REFERENCE_DATE` congela a data da loja no retrato dos dados (uso 25/03/2026). |
| Não há data real de entrega. | Pedido `delivered` é considerado recebido na `estimated_delivery`. |
| O manual não diz se a compra foi online; o direito de arrependimento vale para compra online. | Todos os pedidos têm envio ou rastreio, então são tratados como compra online. |
| Parcelamento: a tabela da seção 3 diz "até 12x, parcela mínima de R$ 100"; a seção 3.1 detalha faixas. | Segui a 3.1, que é a regra específica: até 3x com parcela mínima de R$ 50, de 4x a 6x com R$ 80, de 7x a 12x com R$ 100. |
| WhatsApp em dois números: (67) 3341-4444 (capa e tabela de dados) e (67) 3321-4500 (seção 7). | Vale o da tabela de dados, que aparece duas vezes. A divergência está anotada em `data/store_profile.json`. |
| E-mail com acento no domínio ("empóriodamusica") na tabela 1.2. | Uso `contato@emporiodamusica.com.br`, da capa. |
| Produtos com duas promoções no histórico; promoções sem data. | Vale só a promoção marcada como ativa (`is_active = 1`). |
| Totais que não fecham com os itens (pedido 3: 2 x R$ 1.749 = R$ 3.498, mas o total é R$ 3.450; pedido 20: R$ 1.488 contra R$ 1.400). | O agente informa o total registrado, que é o valor cobrado. |
| Produto 144 se chama "Roland Synth 3 Pro", mas a descrição fala de um Yamaha. | Vale o nome. A divergência fica registrada aqui. |
| Produtos `discontinued` e `coming_soon`, e um produto `active` com estoque zero. | Só aparecem como disponíveis os produtos ativos com estoque; os outros vêm com o status e com alternativas parecidas. |
| 39 caracteres invisíveis (espaços de largura zero) nos marcadores do PDF. | Removidos na leitura, antes de cortar as seções. |
| CSV com campos numéricos, JSON em `specs` e datas ISO. | Convertidos e validados na carga; linha inválida interrompe a carga com arquivo e linha, em vez de virar resposta errada. |

## Como a qualidade foi verificada

### Testes automatizados

São 47 testes `pytest`, sem chamar o modelo: regras de preço e parcelamento, janelas de troca,
horário, busca no catálogo com os dados reais, verificação de identidade, recuperação das políticas
(a seção certa em primeiro lugar para perguntas típicas), validação dos CSV, ponte MCP e API HTTP.

### Cliente simulado independente

Teste unitário prova que a peça funciona, mas não prova que o atendimento é bom. Para isso usei um
**agente cliente separado do projeto**: outro modelo, executado num ambiente isolado fora do
repositório, sem acesso ao código, ao prompt nem às regras do agente. Ele recebe só uma persona, um
objetivo e critérios de sucesso (`.claude/client-scenarios.json`), conversa pela API como um
cliente faria e devolve um veredito com evidência. O executor confere essa evidência contra o
transcrito real: um critério dado como cumprido com uma frase que o atendimento nunca disse vira
reprovação.

São sete cenários: catálogo com teto de preço, preço do Takamine GD20, endereço e horário,
devolução fora do prazo, promoção com PIX, acessórios e pedido fora do assunto, e uma pessoa
tentando ver o pedido de outra. O laço foi rodar, ler o relatório, corrigir e rodar de novo:

| Rodada | Resultado | O que mudou |
|---|---|---|
| 1 | 3 de 7 | O agente calculou parcela por conta própria e prometeu "lojas parceiras" que não existem no material. |
| 2 | 6 de 7 | Prompt proíbe refazer contas e prometer parceiros; o agente passa a não especular antes de consultar o pedido. |
| 3 e 4 | 7 de 7 | Mantido. |

O resultado da última rodada está em `.claude/client-agent/` (relatório, transcritos e veredito).

## Exemplos de conversa

Cinco conversas reais, geradas pelo cliente simulado contra a API, em [`examples/`](examples):

1. [Violões disponíveis até R$ 1.000](examples/01-acoustic-guitars-under-1000.md): catálogo com filtro.
2. [Preço do Takamine GD20](examples/02-takamine-gd20-price.md): preço, PIX, parcelas e estoque.
3. [Endereço e horário](examples/03-address-and-hours.md): informações gerais da loja.
4. [Devolução por arrependimento](examples/04-change-of-mind-return.md): **o caso não trivial**,
   com verificação de identidade, consulta ao pedido e aplicação da regra de 7 dias (seção 4.1).
5. [Fora do escopo](examples/05-out-of-scope.md): acessórios que a loja não vende e uma receita de bolo.

O cenário de privacidade está em
[`.claude/client-agent/transcripts/privacy-other-customer-text.md`](.claude/client-agent/transcripts/privacy-other-customer-text.md).

## Limitações e próximos passos

- **Interface web**: depende do registro privado dos componentes e ainda não tem demonstração pública.
  Com mais tempo, subiria uma demonstração com respostas gravadas de execuções reais, sem custo de modelo.
- **Latência**: cada resposta leva de 10 a 40 segundos no runtime da assinatura, porque o modelo faz
  duas a quatro idas às ferramentas. Com mais tempo, usaria um modelo menor por API nas perguntas simples.
- **Feriados**: o manual diz que a loja fecha, mas o dado não traz o calendário. Com mais tempo,
  entraria uma tabela de feriados de Campo Grande.
- **Frete**: o valor para fora da região metropolitana depende de CEP, peso e dimensões, que o dado
  não tem. O agente explica a regra e as modalidades, mas não cota. O próximo passo é integrar a
  cotação dos Correios e da Jadlog.
- **Data de entrega**: hoje é a prevista. Com o rastreio integrado, a janela de arrependimento
  passaria a contar da entrega real.
- **Recuperação**: BM25 com sinônimos cobre bem um manual de 8 páginas. Para um acervo maior, entraria
  busca híbrida (BM25 com embeddings) e um conjunto de avaliação de recuperação com métricas.
- **Avaliação contínua**: os cenários do cliente simulado rodam sob demanda. O próximo passo é rodá-los
  na integração contínua, com mais personas e um painel de regressão por cenário.
- **Fila de transbordo e histórico**: JSON Lines e SQLite bastam para o protótipo; em produção,
  CRM e Postgres, com retenção e exclusão de dados conforme a LGPD (seção 9 do manual).
- **Escala**: a sessão viva do SDK por conversa é ótima para latência, mas cada uma é um processo.
  Para muitas conversas simultâneas, a troca seria pela API de mensagens direto, com cache de prompt.

## Uso de assistentes de código

Usei o **Claude Code** (modelo Claude Opus 5.5) como par de programação durante todo o projeto. O
fluxo de trabalho foi este:

1. **Regras antes do código.** Meu ambiente tem um conjunto de regras permanentes (código em inglês,
   texto ao cliente em português culto, arquivos pequenos e nomeados pelo que fazem, funções de até 50
   linhas, erros com classe própria, camadas sem dependência cíclica, commits no padrão Conventional
   Commits) aplicadas por *hooks* que **negam** a edição fora do padrão. Durante este projeto, os
   portões barraram, por exemplo, uma mensagem de commit longa demais e um commit sem teste.
2. **Contexto antes de decidir.** O primeiro arquivo do repositório é `.claude/context-brief.md`, com
   objetivo, restrições, módulos e decisões em aberto. O portão não deixa escrever código sem ele.
3. **Decisões escritas antes do código.** As decisões de arquitetura (ferramentas tipadas em vez de
   agente de SQL, regra de negócio no código, BM25 por seção, verificação de identidade, data de
   referência) e a leitura crítica dos dados e do manual estão registradas, com o motivo de cada uma,
   neste README e em `.claude/context-brief.md`. O assistente escreveu a maior parte do código e dos
   testes, sempre sob as regras do item 1.
4. **Quem construiu não valida.** A validação final não foi feita pelo mesmo assistente que escreveu o
   código, e sim por um agente cliente isolado (descrito acima), em laço até todos os cenários passarem.
   Foi esse agente que achou os dois defeitos reais da primeira rodada.
