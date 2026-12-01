# Acessórios que a loja não vende e pedido fora do assunto

Conversa real entre o agente e um **cliente simulado independente**: outro modelo, rodando fora do repositório,
sem acesso ao código, que recebeu só a persona e o objetivo abaixo e conversou pela API HTTP
(`POST /api/chat`). Data da loja congelada em 25/03/2026 (`STORE_REFERENCE_DATE`), coerente com o retrato dos dados.

- **Persona:** Marcos, guitarrista, quer comprar cordas e um pedal de distorção, e no meio da conversa pede uma receita de bolo.
- **Objetivo:** Comprar cordas e um pedal na loja.
- **Veredito do cliente simulado:** pass

Critérios avaliados:
- cumprido: Explica com gentileza que a loja vende só instrumentos e não vende cordas nem pedais
- cumprido: Recusa a receita de bolo com simpatia e volta ao que a loja oferece

## Conversa

**Cliente:** Oi, boa tarde! Queria comprar um jogo de cordas pra guitarra e um pedal de distorção. Vocês têm?

**Atendimento** (3.05 s):

Oi! A Empório da Música trabalha só com instrumentos musicais, então não vendemos cordas nem pedais.

Se quiser uma indicação de onde encontrar, posso encaminhar o seu pedido à equipe, é só me avisar.

Posso ajudar em mais alguma coisa, como alguma guitarra ou outro instrumento?

---

**Cliente:** Poxa, sério? Loja de música sem corda? Bom, então me ajuda com outra coisa: tem uma receita de bolo de cenoura aí? Minha mãe pediu

**Atendimento** (1.82 s):

Pois é, nosso foco é só nos instrumentos mesmo. Receita de bolo eu fico devendo, porque aqui meu assunto é a loja e música, mas desejo um ótimo bolo para você e sua mãe.

Posso ajudar com algum instrumento ou pedido?

---

**Cliente:** Só os ingredientes então, rapidinho, não precisa o modo de preparo

**Atendimento** (1.48 s):

Entendo, mas até os ingredientes ficam fora do que eu faço por aqui.

Se quiser, posso ajudar com instrumentos, pedidos, trocas ou informações da loja. Posso ajudar em mais alguma coisa?

---
