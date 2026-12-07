---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-orfa
commit: 5187e99287d9aa5cdebb0f78d1feebcb27115a89
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.796, PR 1289, FECHAR-TRAVA-ORFA-NO-FATAL), volta 1

## Parecer
Aprovado no 5187e992.

Revalidação só no delta 50aae3ae..5187e992 (`forge-check parecer delta docs/reviews/v049-fechar-trava-orfa.md`, lido: `bin/forge-fechar` +2, `tests/test_fechar_trava_pr.py` +38, `tests/mutantes/v049-fechar-trava-orfa.json` +10; `revalida: sim`). Fora dele nada foi relido.

A1 (reprovado em a9b99433) resolvido: o `fim` agora faz `wait "$dorme_pid"` depois do `kill` e antes do `rm -f "$trava"` (`bin/forge-fechar:581`). Com `trap '' TERM INT HUP` já posto no `fim`, a espera não é interrompida; o filho tem trap de TERM, então ela dura só o comando em 1.º plano em curso, que é o que a trava protege. Para o `dormir` (sleep), o `wait` volta logo depois do `kill`.

A2 resolvido: o teste novo (`test_term_ao_pid_com_o_filho_do_2b_num_comando_em_primeiro_plano_espera_o_filho`) prende o filho `--trazida` no `gh pr merge` (o embrulho grava o `$PPID` e espera `solta`), confere que quem chama o merge é o filho e não o pai, manda TERM ao pai e afirma pai vivo, filho vivo e trava presente; depois de soltar, o pai sai com 143 e a trava some. É o formato da S1 da segurança. O `finally` limpa o grupo com `killpg`.

A guarda nova (`bin/forge-fechar:581`, o `wait` trocado por `true`) tem mutante declarado em `tests/mutantes/v049-fechar-trava-orfa.json`, um por guarda, e ele morre pelo teste novo.

Comportamento residual, julgado aceitável: com o TERM pendente, o filho termina o `gh pr merge` e sai pelo trap (143) sem gravar o `mesclado` nem limpar. A trava só sai depois disso, então nenhuma rodada concorrente mescla de novo; a rodada seguinte acha o PR já MERGED com este head e segue pelo caminho idempotente que já existe (cabeçalho `:60`; passo 6, "PR já MERGED não repete o merge"; passo 7, com prova de MERGED). Não se perde estado que só o filho tivesse.

Verificações:
- ci: 5187e99287d9aa5cdebb0f78d1feebcb27115a89 verde
- leitura do CI: `gh pr checks 1289`, run 47829118667 no headSha 5187e992: suíte 1/10 a 10/10, passos, verificações longas, instalação, catraca, teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera deste parecer.
- `python3 -m unittest tests.test_fechar_trava_pr` (FORGE_SUITE_PROCS=1): 19 testes, OK.
- `bin/forge-mutante tests/mutantes/v049-fechar-trava-orfa.json --processos 1`: os 6 mutantes declarados morreram (`:624`, `:626`, `:627`, `:2373`, `:1434`, `:581`).
- `shellcheck bin/forge-fechar`: sem saída.
