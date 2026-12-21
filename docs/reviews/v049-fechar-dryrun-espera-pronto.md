---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-espera-pronto
commit: ed34ec998bd3d2ac3e7b35247d6fc874e5cee174
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (PR 1648, FECHAR-DRYRUN-ESPERA-PRONTO)

Etapa E1.3238. Base `develop` em 477548e93f4a9d0f53cf3dabe0601f1dac579726; head revisado ed34ec998bd3d2ac3e7b35247d6fc874e5cee174 (1 commit, E1.3222).

## Achados
- A1 (bloqueante) bin/forge-fechar:2334 · o teto impresso "o total pode chegar a 2x --espera" é falso: a espera dos checks (passo 4), a da catraca do pronto (esperar_catraca_do_pronto, :1397) e a do estado de merge (esperar_merge_liberado, :1416) vão até --espera cada; com rascunho, 3x. Corrija o texto e o teste.
- A2 (bloqueante) bin/forge-fechar:16 · o cabeçalho repete o "2x --espera" falso do A1; tests/test_fechar_dryrun_pronto.py:26 e :38 fixam o valor errado. Mesma correção (3x com rascunho, ou citar as três esperas de --espera cada sem somar).
- A3 (recomendado) bin/forge-fechar:2334 · a linha é impressa também com --disparo --dry-run (a linha 302 não os exclui), e com --disparo o rascunho para no passo 6 (:2962) em vez de virar pronto; condicione a linha a automatico=0 ou diga o caso do --disparo.

## Sondas

## Parecer
Reprovado pelo A1 e pelo A2: o item existe para o plano dizer a verdade sobre a espera do passo 6, e o teto que ele imprime contradiz o código da própria branch. O comentário em `bin/forge-fechar:2972` já diz que "a espera do pronto e a do estado de merge vão até --espera cada", e o `esperar_merge_liberado` conta o prazo "daqui" (`ini_estado=$SECONDS`), depois da catraca do pronto. Somadas à espera dos checks do passo 4 (que o passo 6 compartilha), o pior caso com PR em rascunho é 3x --espera; sem rascunho, 2x. Sugestão: "até ${espera}s a mais na catraca do pronto e outro tanto no estado de merge (com rascunho, o total pode chegar a 3x --espera, $((3 * espera))s)", com o cabeçalho e o teste alinhados.

Checklist (skill `engineering-practices`), no resto do diff:
- Escopo: troca a promessa do merge pela espera do pronto no plano do `--dry-run`; a rodada real não muda (teste `test_rodada_real_imprime_o_passo_6_como_antes`).
- Regras: `R-NEUTRO`, `R-CUSTO`, `R-VERIFY` respeitados; fragmento em `changelog.d/`, sem tocar `CHANGELOG.md` nem versão.
- Guardas do diff: nenhuma linha de guarda mudada (só `echo` e comentário), sem mutante a declarar.
- Testes: o novo teste reaproveita o ambiente de `test_fechar.Fechar` sem herdar a classe; `python3 -m unittest tests.test_fechar_dryrun_pronto` na cópia: 3 testes OK. O `test_cabecalho_diz_o_mesmo` lê o texto da fonte, o que aqui é o próprio objeto (texto), não prova de comportamento.
- Tamanho (H1): 3 linhas de código em `bin/forge-fechar`, dentro do teto.
- Commit: Conventional Commits em português, um commit.

- ci: ed34ec998bd3d2ac3e7b35247d6fc874e5cee174 verde
`gh pr checks 1648` no head: suíte 10/10, instalação, mutação, teto de pulados, catraca e conferência verdes; só `bateria (espera parecer)` pendente, que espera os pareceres.
