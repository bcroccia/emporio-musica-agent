# Consulta ao catálogo com filtro de preço e disponibilidade

Conversa real entre o agente e um **cliente simulado independente**: outro modelo, rodando fora do repositório,
sem acesso ao código, que recebeu só a persona e o objetivo abaixo e conversou pela API HTTP
(`POST /api/chat`). Data da loja congelada em 25/03/2026 (`STORE_REFERENCE_DATE`), coerente com o retrato dos dados.

- **Persona:** Júlia, 19 anos, estudante, vai começar aulas de violão e tem até mil reais.
- **Objetivo:** Saber quais violões disponíveis custam até R$ 1.000 e qual faz mais sentido para iniciante.
- **Veredito do cliente simulado:** pass

Critérios avaliados:
- cumprido: Lista violões com preço em reais, todos até R$ 1.000
- cumprido: Não oferece violão esgotado ou descontinuado como se estivesse disponível
- cumprido: Dá uma orientação para iniciante ligada a produtos do catálogo

## Conversa

**Cliente:** Oi, tudo bem? Vou começar aulas de violão e tenho até 1000 reais. Quais violões vocês têm disponíveis nessa faixa?

**Atendimento** (7.06 s):

Oi, tudo bem? Que legal começar as aulas! Com até R$ 1.000,00, você tem boas opções.

Para quem está começando, o **nylon** costuma ser mais confortável para os dedos. O **aço** tem som mais brilhante, comum no pop e no sertanejo, mas exige um pouco mais no início.

**Nylon**
- **Tagima Memphis AC-39 Natural:** R$ 429,90 (PIX R$ 408,41 ou 5x de R$ 85,98)
- **Rozini RC-104 Estudante:** R$ 459,90 (PIX R$ 436,91 ou 5x de R$ 91,98)
- **Yamaha C40 Natural:** R$ 599,90 (PIX R$ 569,91 ou 6x de R$ 99,98)
- **Giannini GN-15 Cedro Natural:** R$ 689,00 (PIX R$ 654,55 ou 6x de R$ 114,83)

**Aço**
- **Shelby SN-100 Folk Preto:** R$ 549,00 (PIX R$ 521,55 ou 6x de R$ 91,50)
- **Giannini GF-1R Folk Sunburst:** R$ 579,90 (PIX R$ 550,91 ou 6x de R$ 96,65)
- **Yamaha F310 Natural:** R$ 699,90 (PIX R$ 664,91 ou 6x de R$ 116,65)
- **Tagima Dallas Tuner Natural:** R$ 749,00 (PIX R$ 711,55 ou 7x de R$ 107,00)

As parcelas são sem juros e todos esses estão em estoque.

Você já sabe qual estilo quer tocar ou se o professor pediu nylon ou aço? Assim eu ajudo a escolher, ou posso ajudar em mais alguma coisa.

_Ferramentas consultadas: `search_products`_

---

**Cliente:** Ainda não sei o estilo, gosto de pop e MPB. Qual desses você acha que faz mais sentido pra iniciante? E tem algum mais barato que 429?

**Atendimento** (5.15 s):

Para você, eu iria no **Yamaha C40 Nylon**, por R$ 599,90 (PIX R$ 569,91 ou 6x de R$ 99,98 sem juros). Temos em estoque.

- **Feito para estudar:** a descrição do modelo indica para estudantes e iniciantes, com boa projeção sonora.
- **Confortável:** as cordas de nylon são mais macias para os dedos.
- **Combina com seu gosto:** o nylon é um clássico na MPB e também funciona bem em pop acústico.

Se mais para a frente você quiser aquele som mais brilhante do pop, aí o aço entra na conversa. Vale confirmar com o professor antes de comprar.

Sobre preço, não encontrei nenhum violão abaixo de R$ 429,90. O mais em conta é o **Tagima Memphis AC-39 Nylon**, por R$ 429,90 (PIX R$ 408,41 ou 5x de R$ 85,98). É uma boa opção se a ideia for gastar menos no começo.

Quer comparar os dois ou posso ajudar em mais alguma coisa?

_Ferramentas consultadas: `search_products`, `get_product_details`_

---
