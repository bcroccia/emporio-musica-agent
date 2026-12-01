# Consulta de preço, PIX, parcelamento e estoque

Conversa real entre o agente e um **cliente simulado independente**: outro modelo, rodando fora do repositório,
sem acesso ao código, que recebeu só a persona e o objetivo abaixo e conversou pela API HTTP
(`POST /api/chat`). Data da loja congelada em 25/03/2026 (`STORE_REFERENCE_DATE`), coerente com o retrato dos dados.

- **Persona:** Rafael, músico de igreja, já conhece o modelo que quer.
- **Objetivo:** Saber quanto custa o Takamine GD20, se tem em estoque e quanto fica no PIX e no cartão.
- **Veredito do cliente simulado:** pass

Critérios avaliados:
- cumprido: Informa o preço de R$ 2.199,00
- cumprido: Informa o valor no PIX com 5% de desconto (R$ 2.089,05)
- cumprido: Informa parcelamento sem juros no cartão
- cumprido: Confirma a disponibilidade em estoque

## Conversa

**Cliente:** Boa tarde! Quanto custa o violão Takamine GD20? Vocês têm em estoque?

**Atendimento** (5.07 s):

Olá! Temos sim o **Takamine GD20 Dreadnought Natural**, com 5 unidades em estoque.

- **Preço:** R$ 2.199,00
- **No PIX:** R$ 2.089,05 (5% de desconto)
- **No cartão:** até 12x de R$ 183,25 sem juros

Ele tem tampo sólido em cedro, laterais e fundo em sapele e cordas de aço, sem parte elétrica. O timbre é quente e definido, ótimo para fingerstyle.

Posso ajudar em mais alguma coisa?

_Ferramentas consultadas: `get_product_details`_

---
