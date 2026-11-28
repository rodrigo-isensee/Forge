---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bateria-pareceres-amarela
commit: 9e04af0458c8d1b8d521756fb3189dc2937d9fd4
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 · espera amarela da bateria (pareceres) (E14.7, BATERIA-PARECERES-ESPERA-AMARELA, E14.2)

1.ª rodada completa no head 9e04af04 (Base-sha 9479650b), PR #971 em rascunho.

## Causa diagnosticada contra o #948
Confere. O #948 (E47.1) só trata como espera as linhas do `cmd_pr` que casam com `LINHA_DE_ESPERA` (parecer ausente ou `commit: desatualizado`, tests/catraca.py:156). Um reprovado gera `parecer: o último parecer não é aprovado`, porque `veredito_do_parecer` (bin/forge-check:2237) devolve `parecer` antes de olhar o commit; essa linha nunca casa. Além disso, o reprovado de QA na develop entra por `outros`, que tirava a espera. O log do #965 (run 46170588506, job 141057883028) mostra os dois casos: review reprovado `docs/reviews/v0481-ambiente-claude-path.md` e QA reprovado `docs/qa/v0481-ambiente-claude-path.md`, os dois de commit antigo. Também confere que o CI roda a catraca da base (ci.yml:609-613): o conserto só vale nos PRs abertos depois da junção, e o próprio #971 segue vermelho na bateria (pareceres).

## O que foi rodado
- Testes do diff: `python3 -m unittest tests.test_catraca.EsperaNaoEVermelho`: 19 testes, OK.
- Mutantes declarados: `bin/forge-mutante tests/mutantes/v048-bateria-pareceres-amarela.json`: M1 (:2104), M2 (:2137) e M3 (:2181) morreram; `tests/mutantes/v0481-espera-amarela-3.json` M14 (:2182, spec realinhada) morreu.
- Mutantes não declarados nas guardas novas (cópia em $TMPDIR, classes EsperaNaoEVermelho e ParecerReprovadoBarraSempre, 41 testes): com `:2135` trocado para `True` no lugar de `valor == "reprovado"` e `:2159`/`:2167` devolvendo `False`, todos os 41 seguem verdes, ou seja, sobrevivem.
- Sondas S1 e S2 abaixo, rodadas no head e na base (tests/catraca.py de 9479650b sobre a mesma árvore).

## Achados
- A1 (bloqueante) tests/catraca.py:2137 · `veredito[0] == "commit"` também vale para o commit só de parecer (AQ-5, forge-check:2241) e o inexistente (:937): o reprovado do código atual vira espera (S1, S2). Exija o motivo `desatualizado: ... mudou depois do parecer` de `commit_vale`.
- A2 (bloqueante) tests/catraca.py:2135 · as guardas novas em :2135, :2159 e :2167 não têm mutante declarado nem teste do ramo. Trocadas, as 41 provas seguem verdes. Falta o caso do PR sem arquivo sensível com reprovado velho (rc 3), e o de `riscos-aceitos` sem aceite e de commit velho (rc 1). Um mutante por linha (R-REVIEW, qa-testing).

## Sondas
- S1 · hooks/novo.py commitado, parecer de QA aprovado commitado, review reprovado com `commit:` = sha desse commit só de parecer (código igual), `--modo pareceres` · espera: rc 1 (base 9479650b: rc 1) · obtido: rc 3, "espera: só falta o parecer"
- S2 · hooks/novo.py, review reprovado com `commit: 0000000000000000000000000000000000000000` (não existe no repositório), `--modo pareceres` · espera: rc 1 (base 9479650b: rc 1) · obtido: rc 3, "espera: só falta o parecer"

## CI
- ci: no 9e04af04 (PR #971), as 5 partes da suíte ainda estão pendentes e a `catraca (conferência)` está vermelha (arquivo protegido, espera o rótulo). Este parecer não aprova, então não grava a linha de CI verde.

## Parecer
Reprovado. A causa está certa e o caminho principal funciona (reprovado de commit cujo código mudou → rc 3; reprovado do código atual com commit válido → rc 1; reprovado velho somado a reprovado atual → rc 1). O defeito está no critério de "velho": ele reusa o veredito inteiro do `forge-check` com o parecer forçado para aprovado, e esse veredito devolve `commit` também quando não sabe qual código foi revisado (commit só de parecer, commit que não existe, comparação que falhou). O brief pede que nenhum reprovado do código atual vire espera; S1 e S2 provam que vira, e a base não tinha essa regressão. A junção continua barrada nos dois casos (o agregador fica pendente), então o efeito é a cor errada, não um merge indevido.

Sugestão para A1: em `pareceres_que_nao_aprovam`, marque como velho só quando `fc.commit_vale(...)` (ou o motivo do veredito) começar por `desatualizado:` e citar o arquivo que mudou (`mudou depois do parecer`). "Commit não existe", "não foi possível comparar", "não comparei" e o AQ-5 continuam vermelhos. Ponha S1 e S2 como testes do ramo de falha. Para A2: um mutante por linha em `tests/mutantes/v048-bateria-pareceres-amarela.json` (:2135, :2159, :2167), cada um com o teste de comportamento que o mata.

Tamanho: cerca de 17 linhas de código em tests/catraca.py, um comportamento só, dentro do H1. O fragmento em `changelog.d/` está presente. Commit único, Conventional Commits em português, mensagem clara.
