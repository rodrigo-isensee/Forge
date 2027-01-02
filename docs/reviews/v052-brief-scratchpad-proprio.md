---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-brief-scratchpad-proprio
commit: 5527045e61985039187b2c9f5d1c89065a69ef89
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052 · pasta de rascunho própria de cada delegação (PR 2129)

## Achados

- A1 (recomendado) bin/forge-check:12777 · reproduzido: o `replace("_", "-")` junta os pedidos `ex_1` e `ex-1` na mesma pasta (`ex-1-codigo-E1.1`); a base os separava. O `_` já passa na forma fechada do pedido: limpe só a parte própria e deixe o id como está.
- A2 (recomendado) bin/forge-check:12776 · reproduzido: sem etapa coberta, com branch `melhoria/çã` ou sem branch, a pasta volta a ser `<pedido>-<etapa>`, igual para dois papéis. Não piora a base. Sugestão: usar o papel do destino quando a parte própria ficar vazia.
- A3 (recomendado) bin/forge-check:12776 · reproduzido: com a mesma etapa coberta, as branches `melhoria/x` e `melhoria/y` recebem a mesma pasta. Só ocorre ao delegar duas vezes a mesma etapa, e o K-166 só recusa a já conferida. Não piora a base.
- A4 (recomendado) tests/test_brief_scratchpad_proprio.py:8 · o `import re` novo não é usado no arquivo; tire-o.

## Sondas

- S1 · pedidos `ex_1` e `ex-1`, etapa codigo, na base e no head · espera: pastas diferentes · obtido: base `ex_1-codigo` e `ex-1-codigo`; head `ex-1-codigo-E1.1` nos dois
- S2 · branch `melhoria/çã`, papéis revisor-a e revisor-b, sem etapa coberta · espera: pastas diferentes · obtido: `exemplo-codigo` nos dois, na base e no head
- S3 · etapa coberta E1.1, branches `melhoria/x` e `melhoria/y` · espera: pastas diferentes · obtido: `exemplo-codigo-E1.1` nas duas; na base, `exemplo-codigo` nas duas
- S4 · branch `melhoria/x`, papel revisor-a, sem etapa coberta · espera: pasta própria · obtido: `exemplo-codigo-x-revisor-a`; na base, `exemplo-codigo`

## Parecer

Aprovado. No uso normal, em que cada delegação cobre uma etapa do pedido, a pasta passa a ser própria: o número da etapa entra no nome, e o `etapa_coberta` exige `--cobre` quando o papel tem mais de uma. O defeito medido, duas etapas do mesmo pedido na mesma pasta, sai.

**"Nunca a mesma pasta" não vale em todo caso.** Restam o nome sem caractere aproveitável (A2) e a mesma etapa delegada duas vezes (A3). Nos dois, a base já dava a pasta comum, e por isso são recomendados, não bloqueantes.

**Os dois casos ditos no PR:**

- Nome sem caractere aproveitável: confere com o texto do PR e o teste o registra. O exemplo `a/..` não é nome válido de branch no git, mas `melhoria/çã` cai no mesmo caso (A2).
- Pedido com `_`: o texto do PR não confere. Ele diz que esse pedido "agora recebe a linha", e a base já a dava (S1). O efeito real da troca é o do A1, entre pedidos diferentes na mesma sessão, fora do que esta etapa promete.

**Quem lê a linha segue entendendo.** A busca por "use só a pasta" no código, nos hooks e nas skills só acha o gerador e os testes. A troca para o papel sem Bash casa com qualquer nome de pasta, e o teste dela passa com o nome novo. A volta copia a linha do brief anterior, com teste. Selo e hooks não leem o nome da pasta.

**Testes.** Rodei os dois módulos tocados: 26 testes, todos verdes. No registro do CI, os mutantes SP-M1 a SP-M8 morreram; o SP-M4 morreu por erro do teste, não por asserção, o que basta para a guarda dele. Não rodei a suíte completa nem mutação.

**Tamanho e forma.** Duas linhas de código no lugar de uma, um comportamento só, fragmento do changelog presente.

afrouxamento real: não. Nenhuma recusa sai: a linha continua a depender de etapa, tipo e `interpolacao_segura`, e nenhum teste foi apagado. A asserção mudada passou a exigir o nome novo por inteiro.

- ci: 5527045e61985039187b2c9f5d1c89065a69ef89 verde
