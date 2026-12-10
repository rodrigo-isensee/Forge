---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-casos-de-borda
commit: 5d84dbe2735aa48b502e412e1b7e53cfd145090b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1269, I-289, E1.656)

- ci: 5d84dbe2735aa48b502e412e1b7e53cfd145090b verde
- detalhe do CI: run 47585948193 (CI) no head 5d84dbe2, todos os jobs concluídos `pass` (suíte 1/10 a 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, árvore já provada, `bateria (pareceres)`); os jobs `push na develop` e a cobertura informativa ficam `skipping` por desenho; `bateria (espera parecer)` pendente espera este parecer. Catraca no run 47585948149 (`catraca` e `catraca (conferência)` verdes).

## Escopo conferido
Diff `d7841adc..5d84dbe2` (um commit, E1.647): `bin/forge-mutante` (docstring em :97, `PARECER_SOLTO` em :1080, `parecer_solto` em :1083, `estado_da_arvore` em :1092, uso em `mudanca_da_arvore` :1097 e no `antes` de `principal` :1106), `tests/test_forge_mutante.py` (`rodada` com a `sujeira` parametrizada, `na_pasta` :339 e dois testes :349 e :359), `tests/mutantes/v049-mutante-casos-de-borda.json` (M1 a M4) e `changelog.d/v049-mutante-casos-de-borda.md`.

## Checklist
1. Pedido: só a conferência da árvore durante a rodada (`antes` e `mudanca_da_arvore`) passa a ignorar o `.md` não rastreado direto em docs/reviews, docs/qa ou docs/security; os avisos e a recusa por spec fora do commit (:902, :926, :1437) seguem lendo o `git status` inteiro, o que fica fora do pedido e é o lado conservador.
2. Regras: sem shell, sem rede, nada de projeto (`R-NEUTRO`), nada pago (`R-CUSTO`).
3. Legível: duas funções pequenas com docstring e o ID I-289; a regex é ancorada (`fullmatch`), o nome não atravessa pasta (`[^/"\\]+`) e a linha citada pelo git (`"..."`) não casa, então cai como mudança.
4. Erros e borda: o link simbólico no caminho é pego pelo `realpath` contra a raiz; pasta inteira não rastreada (`?? docs/reviews/`) não casa e conta como mudança. Rodado de subpasta, o `realpath(".")` difere da raiz e o parecer conta como mudança: falha para o lado seguro.
7. Testes: comportamento pelo `principal` com o `git status` dublado; o positivo nas três pastas e sete negativos (tests/, bin/, raiz, `.py` em docs/reviews, link em docs/qa para bin/, `../`, subpasta). Rodados aqui, um por vez: os dois testes novos e os dois anteriores de `ArvoreQueMuda`, todos OK. Mutantes não rodados (o brief os deixa ao CI; a catraca do head está verde).
Guardas e mutantes: quatro linhas de guarda mudadas (o `if not fullmatch`, o `return` do `realpath`, o filtro do `estado_da_arvore`, a regex), um mutante cada (M1 a M4), cada um apontando o teste que o mata: M1 pelo `?? tests/...`, M2 pelo link, M3 pelo positivo, M4 pelo `.py` em docs/reviews.
9. Commits: um, Conventional Commits em português, com o fragmento de changelog.
11. Teste de ausência: `assertNotIn("árvore", erro)` lê a mensagem de parada, que segue contendo "árvore" (bin/forge-mutante:1132 e :1136).
Tamanho (H1): cerca de 20 linhas de código em `bin/forge-mutante`, dentro das 150.

## Parecer
Aprovado. O diff faz o que I-289 pede, sem mais: o parecer ainda não commitado deixa de abortar a rodada do `forge-mutante`, e o resto não rastreado (código, tests/, bin/, link, nome com pasta) segue parando-a. Cada guarda nova tem mutante declarado e teste do ramo de falha. CI do head verde.
