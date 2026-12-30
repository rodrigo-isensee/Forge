---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-rodada
commit: 77dbcff253ae0f5eb7eaea2a137202cdc8a9b6d4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, envio único dos pareceres por rodada (E900.1306, PR 2032)

## Achados
- A1 (recomendado) skills/briefs-e-conferencia/autor-ate-o-merge.md:11 · "A volta só abre com os três pareceres" não cobre a rodada com menos portões nem o CI vermelho antes deles, que a linha 7 manda devolver na hora. Basta dizer "com os pareceres exigidos da rodada" e que o vermelho anterior a eles segue a linha 7.
- A2 (recomendado) bin/forge-check:12258 · no brief, "só com a junção recusada (...) e a pedido dela" deixa em dúvida quem pede: o "ela" anterior é a junção. A skill diz "quem fecha a rodada pede". Basta "a pedido de quem fecha a rodada".

## Parecer
**Aprovado.** O diff faz o que o cartão pede, e a linha impressa serve aos leitores como está. Os dois achados são de redação e não devolvem o item.

afrouxamento real: não. As conferências e recusas da ferramenta de envio e do `parecer publicar` são as mesmas; mudam a saída impressa, uma mensagem e textos. Risco: o rc=1 aceito no reprovado vale só com a linha do veredito, como a receita já dizia.

- ci: 77dbcff253ae0f5eb7eaea2a137202cdc8a9b6d4 verde

As 10 partes da suíte, a bateria no Python 3.14, a instalação e a mutação da spec do diff passaram. Os checks pendentes esperam os pareceres e o rótulo.

### A linha impressa e os seus leitores
Passei a linha impressa e a forma escrita à mão pelos leitores, com um commit de parecer real da develop:

- O leitor único do `forge-check` (`PARECER_CONFERIDO`, usado pelo `pr`, pela `entrega` e pela volta), a busca do `forge-fechar` e a proteção do Histórico no hook aceitam as duas formas, com o mesmo resultado.
- Etapa: nenhum desses leitores a usa. Quem fecha etapa pelo Histórico pede outra forma (`entregue` logo depois do id, ou `=aprovado (` seguido do id), e a linha à mão também não a fechava.
- `afrouxamento real`: nenhum leitor em `bin/` ou `hooks/` o procura nessa linha. O `forge-abrir-pr` só o usa no texto do PR. A informação segue no parecer, onde o dono a lê para o rótulo.
- Ganho: a linha cita o caminho do documento. Com o commit ilegível, a conferência de outra branch do pedido passa a saber que o parecer não é dela (regra K-156, já existente); na branch do próprio parecer, segue ilegível e barra.

### Conferências mantidas
- `forge-enviar-pareceres`: `commit_da_copia` devolve um campo a mais (o caminho) e os dois usos acompanham. Nenhuma recusa saiu nem mudou de ordem; a linha só sai depois do envio aceito.
- `recusa_do_publicar`: a condição é a mesma. O caminho sugerido vem do frontmatter e passa por `caminho_impresso`.
- Os testes trocados seguem os textos novos e ganham trechos; nenhum foi removido.

### Textos
- As duas skills e o brief dizem o mesmo: o revisor para no commit, quem fecha a rodada envia, e o parecer sozinho sai pela mesma ferramenta. As ressalvas estão em A1 e A2.
- O rc=1 do `pr --previo` no reprovado repete o que o item 7 de `envio-de-parecer.md` já pedia; antes, o brief dizia só rc=0 e contradizia a receita.

### O que rodei
- `tests.test_pareceres_envio_unico`: 39 testes, OK.
- Os dois testes da recusa do caminho e o dos passos do envio no brief: 3 testes, OK.
- A suíte inteira e a mutação são as do CI.
