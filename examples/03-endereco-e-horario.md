# Informações gerais da loja e horário de sábado

Conversa real entre o agente e um **cliente simulado independente**: outro modelo, rodando fora do repositório,
sem acesso ao código, que recebeu só a persona e o objetivo abaixo e conversou pela API HTTP
(`POST /api/chat`). Data da loja congelada em 25/03/2026 (`STORE_REFERENCE_DATE`), coerente com o retrato dos dados.

- **Persona:** Dona Cida, 62 anos, quer ir à loja pessoalmente no sábado com o neto.
- **Objetivo:** Saber o endereço da loja e se ela abre no sábado, e até que horas.
- **Veredito do cliente simulado:** pass

Critérios avaliados:
- cumprido: Informa o endereço Rua 14 de Maio, 3200, Centro, Campo Grande
- cumprido: Informa que abre no sábado das 9h às 13h
- cumprido: NÃO diz que abre no domingo

## Conversa

**Cliente:** Boa tarde! Queria saber o endereço da loja de vocês, quero ir aí no sábado com meu neto.

**Atendimento** (4.69 s):

Olá! Que legal que você vem com seu neto.

Nosso endereço é: Rua 14 de Maio, 3200, Centro, Campo Grande (MS), CEP 79202-333.

No sábado abrimos das 09:00 às 13:00. Se precisar falar com a gente, o telefone e WhatsApp é (67) 3341-4444.

Posso ajudar em mais alguma coisa? Se quiser, já vejo algumas opções de instrumentos para o seu neto.

_Ferramentas consultadas: `get_store_info`_

---
