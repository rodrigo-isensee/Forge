---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-diz-pronto
commit: 0d35fb594f23e1c29c55f6a72a63669471d5f3c1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (PR 1479, forge-fechar diz quando o rascunho vira pronto)

1.ª rodada (E1.2123), base b393a0a6, head 0d35fb59. Diff: 1 linha de código em `bin/forge-fechar:2732`, teste em `tests/test_fechar_rascunho.py`, spec `tests/mutantes/v049-fechar-diz-pronto.json` e fragmento `changelog.d/v049-fechar-diz-pronto.md`.

## Achados

- A1 (recomendado) tests/test_fechar_rascunho.py:37 · o teste confere que a linha registro sai, mas não que sai antes do gh pr ready (o cartão pede "antes"): mutante à mão que põe o echo depois do gh pr ready sobrevive (4 testes OK); conferir a ordem pela saída do falso do gh ou pelo log de chamadas.

## Parecer
Aprovado. O cartão E1.2116 pede uma linha `registro:` com o número do rascunho antes do `gh pr ready`, só no ramo do rascunho, com passo, ordem e rc iguais: a linha nova está dentro do `if [ "$pre_rascunho" = true ]`, antes do `gh pr ready`, é só um `echo` (não muda rc nem ordem das chamadas) e usa `$pr_n` e `$remoto_sha`, já lidos por `ler_pr_antes_do_merge` logo acima. Não afrouxa nada; tamanho dentro do H1 (1 linha de código, 1 comportamento). Segue o formato das outras linhas `registro:` do script.

Conferência (R-REVIEW, R-PROVA):
- teste do item: `python3 -m unittest tests.test_fechar_rascunho` · 4 testes OK no head.
- mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v049-fechar-diz-pronto.json` · os dois morreram (bin/forge-fechar:2732, a linha calada; bin/forge-fechar:2729, a linha fora do ramo do rascunho).
- cobertura: `bin/forge-mutante --cobertura --base b393a0a6` · bin/forge-fechar:2732 coberta pela spec do pedido.
- mutante à mão: trocar `#$pr_n` por `#$ref` na linha nova · morreu (1 falha); mover a linha para depois do `gh pr ready` · sobreviveu (A1, recomendado).
- shellcheck em bin/forge-fechar · sem aviso.
- regras de commit (R-FLUXO, R-VERIFY): 1 commit Conventional em português na branch, PR em rascunho; fragmento de changelog presente.

- ci: 0d35fb594f23e1c29c55f6a72a63669471d5f3c1 verde
