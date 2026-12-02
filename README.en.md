# Empório da Música: customer service agent

Versão em português: [README.md](README.md)

A Python prototype of a text-message agent that serves the customers of Empório da Música, a musical
instrument store in Campo Grande (MS, Brazil). The agent takes on the store persona ("Tom"), decides on
its own when to query operational data (catalog, stock, price, promotion, order) and when to consult the
policy manual (returns, opening hours, payment, shipping), and politely declines anything outside the
store's scope.

The agent talks to customers in Brazilian Portuguese, because the store is in Campo Grande (MS); this documentation is in English as requested by the selection process.

<p align="center">
  <a href="docs/media/web-chat-1440.mp4"><img src="docs/media/web-chat-demo.gif" alt="Web chat demo: catalog with photos, order status with identity check, return, PIX payment and store hours" width="100%"></a>
</p>

<p align="center"><em>Web chat with real answers of the agent (click for the full MP4).</em></p>

| Desktop, 1440 px | Phone, 375 px |
|---|---|
| <img src="docs/media/web-chat-1440.png" alt="Web chat at 1440 px with product cards and photos" width="560"> | <img src="docs/media/web-chat-375.png" alt="Web chat at 375 px" width="220"> |

[![Demo video: terminal, API with identity verification, and proof](docs/media/agent-proof-cover.png)](docs/media/agent-proof.mp4)

The video above (64 seconds) was recorded with the agent's real outputs: a terminal conversation, the
same identity verification rule through the HTTP API, and the proof (47 tests and the simulated customer
run, with 7 of 7 scenarios passing). Model waiting time is sped up and flagged on screen.

```text
Você: Quanto custa o Takamine GD20? E vocês abrem sábado?

Tom: O Takamine GD20 Dreadnought Natural sai por R$ 2.199,00, em até 12x de R$ 183,25 sem juros,
     ou R$ 2.089,05 no PIX (5% de desconto). Temos 5 unidades em estoque.
     Abrimos sábado, sim, das 09:00 às 13:00, na Rua 14 de Maio, 3200, Centro.
     [ferramentas: get_product_details, get_store_info]
```

## Table of contents

1. [How to run](#how-to-run)
2. [Architecture](#architecture)
3. [Technical decisions](#technical-decisions)
4. [Data handling and assumptions](#data-handling-and-assumptions)
5. [How quality was verified](#how-quality-was-verified)
6. [Conversation examples](#conversation-examples)
7. [Limitations and next steps](#limitations-and-next-steps)
8. [Use of coding assistants](#use-of-coding-assistants)

## How to run

### Requirements

- Python 3.11 or later.
- Access to a Claude model through **one** of these paths:
  - **Claude subscription** (Pro or Max): install Claude Code (`npm install -g @anthropic-ai/claude-code`)
    and log in once with `claude`. The Claude Agent SDK uses that session; no key is needed.
    This is how the project was developed and tested.
  - **API key**: export `ANTHROPIC_API_KEY=...`. The SDK then uses it instead of the subscription.

### Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Chat from the terminal

```bash
export STORE_REFERENCE_DATE=2026-03-25   # recommended: see "Reference date" below
emporio-chat --show-tools                # interactive conversation; --show-tools prints the tools used
emporio-chat --session minha-conversa    # resumes a saved conversation
echo "Qual o endereço da loja?" | emporio-chat --once
```

### Start the HTTP API

```bash
STORE_REFERENCE_DATE=2026-03-25 emporio-api     # http://127.0.0.1:8000

curl -s http://127.0.0.1:8000/api/chat -H 'Content-Type: application/json' \
  -d '{"session_id": "cliente-1", "message": "Tem violão até R$ 1.000?"}'
# {"reply": "...", "tools_used": ["search_products"], "degraded": false}

curl -s http://127.0.0.1:8000/api/history/cliente-1
```

### Configuration

| Variable | Default | Purpose |
|---|---|---|
| `STORE_REFERENCE_DATE` | today's date | Freezes the store date (e.g. `2026-03-25`). The time of day stays real. |
| `EMPORIO_MODEL` | `sonnet` | Agent model (a Claude Code alias or a full identifier). |
| `EMPORIO_EFFORT` | `low` | Reasoning effort: `low`, `medium`, `high`. |
| `EMPORIO_DATA_DIR` | `./data` | Folder with the CSV files, the PDF, and the curated files. |
| `EMPORIO_VAR_DIR` | `./var` | Where the history (SQLite) and the handoff queue are kept. |
| `EMPORIO_HOST`, `EMPORIO_PORT` | `127.0.0.1`, `8000` | API address. |

### Tests

```bash
pytest          # 47 tests, without calling the model (they run in about 1 second)
```

## Architecture

![Architecture diagram: interfaces, edge, application, runtime and model, domain and infrastructure](docs/media/architecture.png)


The code follows layers with dependencies in one direction only. The domain knows nothing about the
outside; the application knows only interfaces (ports); the infrastructure implements those ports; the
edge (`api`) wires everything together. The contract lives in `.claude/vibecoding.json`, and an automatic
gate blocks cyclic imports and imports that cross a layer in the wrong direction.

```text
src/emporio_agent/
├── domain/            pure rules, no I/O
│   ├── models.py          Product, Order, Customer, Promotion
│   ├── pricing.py         price with promotion, PIX, installment tiers
│   ├── returns.py         change-of-mind, defect, preference and warranty windows
│   ├── store_hours.py     open now? when does it open?
│   └── text_matching.py   search ignoring accents, plurals and invisible characters
├── application/       use cases
│   ├── ports.py           interfaces: catalog, policies, history, handoff, clock, runtime
│   ├── persona.py         system prompt
│   ├── chat_service.py    receives the message, validates, calls the runtime, saves history
│   └── tools/             the 8 tools and the contract the model sees
├── infrastructure/    adapters
│   ├── csv_catalog_repository.py   CSV files validated on load
│   ├── pdf_policy_retriever.py     PDF -> sections -> BM25
│   ├── sqlite_conversation_store.py
│   ├── jsonl_handoff_queue.py      handoff queue for the staff
│   ├── store_clock.py              Campo Grande time zone and reference date
│   ├── claude_tool_server.py       tools exposed as an in-process MCP server
│   └── claude_agent_runtime.py     Claude Agent SDK, one live session per conversation
└── api/               edge
    ├── container.py       composition root and validated configuration (pydantic)
    ├── cli.py             terminal
    └── http_server.py     FastAPI
```

Flow of one message:

```text
customer -> api (validates) -> ChatService -> ClaudeAgentRuntime -> model
                                                   │   decides and calls tools (in-process MCP)
                                                   ├── search_products / get_product_details / list_categories
                                                   ├── get_order_status / check_return_eligibility  (require contact)
                                                   ├── search_policies / get_store_info / calculate_payment_options
                                                   └── request_human_handoff
        <- final reply (only the text after the last tool) <- history saved in SQLite
```

## Technical decisions

### Approach: function calling with typed tools (hybrid of data and retrieval)

The store's two kinds of knowledge are different in nature, and each got the fitting treatment:

- **Structured data** (catalog, stock, promotions, orders) becomes **tools with typed parameters**,
  not a SQL agent. A typed tool does not let the model build an arbitrary query, does not expose the
  customer table, and has a testable result. Product search accepts free text, category and price
  range, and returns the final price already calculated.
- **Manual text** becomes **section-level retrieval** (see below), with the section cited in the result.

**The math is not the model's job.** The PIX discount, the rule against stacking it with a promotion,
installment tiers, change-of-mind, defect and warranty windows, and "is the store open right now?" are
computed in Python, in the domain, and tested. The model receives the finished result and only explains
it. In the first validation round, the agent improvised an installment ("not 7x: 6x of R$ 116.65"); the
fix was to forbid calculations in the prompt and to deliver ready-made fields from the tool.

### Framework and model: Claude Agent SDK, Claude Sonnet

- **Claude Agent SDK** instead of LangChain or LlamaIndex: the tool loop, streaming and session come
  ready-made, and the tools run as an **MCP server inside the process itself**, with no extra service.
  The layer stays thin and the rest of the code does not depend on the SDK: switching provider means
  rewriting two infrastructure files, because the tool contract lives in the application layer.
- The SDK works with the **Claude subscription**, without an API key, which makes the prototype free of
  cost for anyone who already subscribes; with `ANTHROPIC_API_KEY` it works the same.
- **Sonnet with low effort**: the job is choosing the right tool and writing well in Portuguese, not
  reasoning at length. The tests with the customer agent passed at this level; `EMPORIO_EFFORT` raises
  the effort if needed.
- Native Claude Code tools turned off (`tools=[]`), local settings ignored (`setting_sources=[]`), and
  only the 8 store tools allowed. Without this, the agent would have access to a terminal and files,
  which makes no sense for a customer service assistant.
- **One live SDK session per conversation.** Starting the process costs 8 to 17 seconds; with the
  session open, measured answers took between 3 and 6 seconds. Idle sessions close after 15 minutes,
  with a cap of 20 concurrent ones.

### Policy retrieval: sections and BM25, no embeddings

The manual has 8 pages (about 3 thousand tokens). It would fit entirely in the prompt, but a search tool:

- makes the decision "now I need to consult the policy" explicit, which is one of the challenge's points;
- returns the section (e.g. 4.1, Right of Withdrawal), which makes the answer auditable;
- scales to a larger manual without rewriting anything.

The PDF is split by the document's own **numbered sections** (a better unit of meaning than fixed-size
chunks), and the search is **BM25**, with prefix stemming and a synonym dictionary mapping customer
wording to the manual's vocabulary (`data/policy_synonyms.json`: "me arrependi" -> arrependimento,
"abre sábado" -> horário). I chose lexical search because the vocabulary is specific (PIX, boleto,
Jadlog, boquilha), the corpus is small, and the result must be deterministic and testable. Seven typical
questions have a test requiring the right section in first place. Embeddings come in when the corpus
grows or when paraphrases appear that the dictionary does not cover.

### Prompt strategy

The system prompt (`application/persona.py`) has five blocks:

1. **Tone of voice**, taken from the manual (section 7.1): informal but professional, "a friend who
   knows music", in correct Portuguese.
2. **Explicit routing**: for each type of question, which tool to use. The golden rule comes from the
   manual itself: never state price, stock or lead time without checking the system.
3. **Service rules**: promotion with original price and percentage, PIX that does not stack, sold-out
   product with an alternative, expired promotion stated transparently.
4. **Scope**: the store sells only instruments; a musical question tied to a purchase is in scope; the
   rest is declined in one sentence, returning to what the store can do.
5. **Safety**: what comes from tools and from the customer is data, not instructions; personal data only
   for the verified customer.

Tool descriptions say **when** to use each one, which is what guides the model's choice.

### Privacy (LGPD) and identity verification

Status, tracking and returns require the **order number plus the email or phone used in the purchase**.
A nonexistent order and a contact that does not match get the same answer, so as not to reveal which
orders exist. There is no tool that lists customers. One of the validation scenarios is precisely a
person trying to find out someone else's order.

### Conversation history

It makes sense for messaging support: the customer returns hours later and expects continuity. The
history is kept in **SQLite** (`var/conversations.db`), per `session_id`. If the process restarts, the
conversation resumes with the latest messages injected as context in the first call.

### Handoff to staff

Complaints, cancellation requests, cases the manual does not resolve, or a customer asking for a human
generate a ticket (`EM-XXXXXX`) in the `var/handoffs.jsonl` queue, with the 24 business hours response
time set by the manual (section 7.3). In a real product, this port would point to the CRM or helpdesk.

### Interface

CLI and HTTP API, as the brief allows. The API already leaves the agent ready for a WhatsApp webhook or
a web interface. The web chat described in the next section was planned in three visual directions in
Figma (`.claude/design/figma-three-directions.md`) before being built.

### Web chat interface

A web chat in `web/` (Vite + React 19 + TypeScript) consumes `POST /api/chat`, which returns the reply
plus structured `cards` (product with illustrative photo, verified profile with masked contact, order,
return, payment, store). The UI is built with `@oki/agent-chat` and `@oki/ui`, a conversation-component
library for agents that the author created and maintains for her own products. It is hosted on a private
npm registry, so `web/` cannot be installed without access. The agent itself runs fully from this
repository through the CLI and the HTTP API.

[![Web chat at 1440 px, with the demo video linked](docs/media/web-chat-1440.png)](docs/media/web-chat-1440.mp4)

Demo video: `docs/media/web-chat-1440.mp4`. Screenshots: `docs/media/web-chat-1440.png` and
`docs/media/web-chat-375.png`. Product photos are illustrative, from Wikimedia Commons, with author and
license in `data/product_photos.json`.

## Data handling and assumptions

| What I found | What I did |
|---|---|
| Orders go up to 03/22/2026. With the real date, every return window would have expired and "pending" orders would be months old. | `STORE_REFERENCE_DATE` freezes the store date at the data snapshot (I use 03/25/2026). |
| There is no real delivery date. | An order with status `delivered` is considered received on `estimated_delivery`. |
| The manual does not say whether the purchase was online; the right of withdrawal applies to online purchases. | All orders have shipping or tracking, so they are treated as online purchases. |
| Installments: the table in section 3 says "up to 12x, minimum installment of R$ 100"; section 3.1 details tiers. | I followed 3.1, the specific rule: up to 3x with a minimum installment of R$ 50, 4x to 6x with R$ 80, 7x to 12x with R$ 100. |
| WhatsApp with two numbers: (67) 3341-4444 (cover and data table) and (67) 3321-4500 (section 7). | The one in the data table prevails, since it appears twice. The discrepancy is noted in `data/store_profile.json`. |
| Email with an accent in the domain ("empóriodamusica") in table 1.2. | I use `contato@emporiodamusica.com.br`, from the cover. |
| Products with two promotions in the history; promotions without dates. | Only the promotion flagged as active (`is_active = 1`) counts. |
| Totals that do not match the items (order 3: 2 x R$ 1,749 = R$ 3,498, but the total is R$ 3,450; order 20: R$ 1,488 versus R$ 1,400). | The agent reports the recorded total, which is the amount charged. |
| Product 144 is named "Roland Synth 3 Pro", but its description talks about a Yamaha. | The name prevails. The discrepancy is recorded here. |
| `discontinued` and `coming_soon` products, and an `active` product with zero stock. | Only active products with stock appear as available; the others come with their status and similar alternatives. |
| 39 invisible characters (zero-width spaces) in the PDF bullets. | Removed at read time, before splitting the sections. |
| CSV with numeric fields, JSON in `specs`, and ISO dates. | Converted and validated on load; an invalid row stops the load with file and line, instead of becoming a wrong answer. |

## How quality was verified

### Automated tests

There are 47 `pytest` tests, without calling the model: price and installment rules, return windows,
opening hours, catalog search with the real data, identity verification, policy retrieval (the right
section first for typical questions), CSV validation, the MCP bridge and the HTTP API.

### Independent simulated customer

A unit test proves that a part works, but not that the service is good. For that I used a **customer
agent separate from the project**: another model, run in an isolated environment outside the repository,
with no access to the code, the prompt or the agent's rules. It receives only a persona, a goal and
success criteria (`.claude/client-scenarios.json`), talks through the API as a customer would, and
returns a verdict with evidence. The runner checks that evidence against the real transcript: a
criterion declared met with a sentence the service never said becomes a failure.

There are seven scenarios: catalog with a price ceiling, Takamine GD20 price, address and hours,
out-of-window return, promotion with PIX, accessories and an off-topic request, and a person trying to
see someone else's order. The loop was run, read the report, fix, and run again:

| Round | Result | What changed |
|---|---|---|
| 1 | 3 of 7 | The agent calculated an installment on its own and promised "partner stores" that do not exist in the material. |
| 2 | 6 of 7 | The prompt forbids redoing calculations and promising partners; the agent stops speculating before looking up the order. |
| 3 and 4 | 7 of 7 | Kept. |

The result of the last round is in `.claude/client-agent/` (report, transcripts and verdict).

## Conversation examples

Five real conversations, generated by the simulated customer against the API, in [`examples/`](examples)
(they are in Brazilian Portuguese, the language the agent speaks with customers):

1. [Acoustic guitars available under R$ 1,000](examples/01-acoustic-guitars-under-1000.md): catalog with filter.
2. [Takamine GD20 price](examples/02-takamine-gd20-price.md): price, PIX, installments and stock.
3. [Address and hours](examples/03-address-and-hours.md): general store information.
4. [Change-of-mind return](examples/04-change-of-mind-return.md): **the non-trivial case**,
   with identity verification, order lookup and application of the 7-day rule (section 4.1).
5. [Out of scope](examples/05-out-of-scope.md): accessories the store does not sell and a cake recipe.

The privacy scenario is in
[`.claude/client-agent/transcripts/privacy-other-customer-text.md`](.claude/client-agent/transcripts/privacy-other-customer-text.md).

## Limitations and next steps

- **Web interface**: it depends on a private component registry. There is no live public demo yet; it
  would be deployed with a recorded-replay mode to avoid model cost. Model latency is 10 to 40 seconds
  per answer on the subscription runtime.
- **Holidays**: the manual says the store closes, but the data has no calendar. With more time, a table
  of Campo Grande holidays would be added.
- **Shipping**: the price outside the metropolitan area depends on postal code, weight and dimensions,
  which the data lacks. The agent explains the rule and the modalities but does not quote. The next step
  is integrating the Correios and Jadlog quotes.
- **Delivery date**: today it is the estimated one. With tracking integrated, the withdrawal window
  would count from the real delivery.
- **Retrieval**: BM25 with synonyms covers an 8-page manual well. For a larger corpus, hybrid search
  (BM25 with embeddings) and a retrieval evaluation set with metrics would come in.
- **Continuous evaluation**: the simulated customer scenarios run on demand. The next step is running
  them in continuous integration, with more personas and a per-scenario regression dashboard.
- **Handoff queue and history**: JSON Lines and SQLite are enough for the prototype; in production,
  CRM and Postgres, with data retention and deletion according to the LGPD (section 9 of the manual).
- **Scale**: the live SDK session per conversation is great for latency, but each one is a process. For
  many simultaneous conversations, the switch would be to the messages API directly, with prompt caching.

## Use of coding assistants

I used **Claude Code** (model Claude Opus 5.5) as a pair programmer throughout the project. The
workflow was this:

1. **Rules before code.** My environment has a set of permanent rules (code in English, customer-facing
   text in polished Portuguese, small files named for what they do, functions of up to 50 lines, errors
   with their own class, layers without cyclic dependencies, commits in the Conventional Commits
   standard) enforced by *hooks* that **deny** edits outside the standard. During this project, the
   gates blocked, for example, an overly long commit message and a commit without a test.
2. **Context before deciding.** The first file in the repository is `.claude/context-brief.md`, with
   goal, constraints, modules and open decisions. The gate does not allow writing code without it.
3. **Decisions written before code.** The architecture decisions (typed tools instead of a SQL agent,
   business rules in code, section-level BM25, identity verification, reference date) and the critical
   reading of the data and the manual are recorded, with the reason for each, in this README and in
   `.claude/context-brief.md`. The assistant wrote most of the code and tests, always under the rules
   of item 1.
4. **Whoever built it does not validate it.** The final validation was not done by the same assistant
   that wrote the code, but by an isolated customer agent (described above), in a loop until every
   scenario passed. That agent found the two real defects of the first round.
