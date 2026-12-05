---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-rerun-tentativa
commit: 05079fcf7f3c8bc9699f1466dbe70ff7a97c06f8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1211, E1.388)

Lido: o diff de `05079fcf` contra a base `9329ef08` (`.github/workflows/catraca.yml`, `tests/test_catraca_rotulo_nao_cancela.py`, `tests/mutantes/v049-catraca-rerun-tentativa.json`, `changelog.d/v049-catraca-rerun-tentativa.md`) e o `catraca.yml` inteiro.

- ci: 05079fcf7f3c8bc9699f1466dbe70ff7a97c06f8 verde
Detalhe: check-runs do commit `05079fcf` (runs 47494985019 CI, 47494985012 Catraca, 47494985017 Obsoletas) todos `success` ou `skipped` (os jobs de push na develop); no head do PR, `gh pr checks 1211` só espera `catraca (espera rótulo)`, do rótulo do dono (classe C, arquivo protegido), e o `teto de pulados` do run do descendente de pareceres.

Ferramentas citadas, sem refazer: `forge-check pr v049` diz classe C (protegido da catraca: `.github/workflows/catraca.yml`), com review e QA pela classe e devops e segurança pelos gatilhos; os pareceres de segurança (`03076460`) e devops (`633f8c83`) estão aprovados no mesmo `commit:`. Suíte do item: `python3 -m unittest tests.test_catraca_rotulo_nao_cancela`, 15 testes, OK. Mutante não rodado nesta máquina (ordem da noite); fica no CI e no QA.

## Achados
- A1 (recomendado) .github/workflows/catraca.yml:111 · A linha `[ "$CONFERENCIA" = success ] || exit 1` é guarda mudada (ganhou `|| exit 1`) e não tem mutante declarado no JSON do pedido; o teste do ramo de falha existe (failure, cancelled, skipped); falta só o RT-M3 com a troca para `!=`.
- A2 (recomendado) tests/test_catraca_rotulo_nao_cancela.py:170 · O RT-M2 só morre por teste que lê o texto do YAML, e o mesmo teste afere `permissions: {}`, outro assunto; a direção do mutante é falha fechada (todo catraca vermelho), por isso não bloqueia; separar as duas asserções.

## Parecer
Aprovado. O conserto faz o que o E1.385 pede (opção A do desenho E1.383), nada além: a conferência exporta `tentativa: ${{ github.run_attempt }}` e o agregador só passa com a conferência em `success` e da mesma tentativa. Isso fecha o buraco: reexecutar só o job `catraca` reaproveita o `success` e as saídas da tentativa anterior da conferência (texto do PR e rodada antigos), mas o `github.run_attempt` do agregador sobe, a comparação falha e a mensagem manda reexecutar a rodada inteira. Os outros caminhos seguem como antes: "Re-run failed jobs" com a conferência vermelha reexecuta ela e o dependente na mesma tentativa; a rodada inteira também. A falha é fechada nos dois sentidos (saída ausente compara vazio e reprova). O `|| exit 1` na primeira guarda é necessário, porque ela deixou de ser o último comando.

Testes: o auxiliar `agregador()` executa o passo real do YAML no bash, com as expressões trocadas por valores e recusa de expressão desconhecida, então os três primeiros testes são de comportamento, não de texto; cobrem o rerun parcial (vermelho), a mesma tentativa (verde) e a conferência vermelha, cancelada ou pulada (vermelho). O subprocesso recebe ambiente limpo.

Tamanho: 10 linhas de código no YAML, um comportamento (H1). Documentação: o `docs/fechamento-integrador.md` já manda não reexecutar a catraca antiga, coerente com a mensagem nova. Commit único em Conventional Commits, com fragmento em `changelog.d/`. A1 e A2 viram cartão depois do merge.
