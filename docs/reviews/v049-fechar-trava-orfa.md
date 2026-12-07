---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-orfa
commit: fda317a3bcbe33a31da960049cb1f0205613533a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.802, PR 1289, FECHAR-TRAVA-ORFA-NO-FATAL), volta 2

## Parecer
Aprovado no fda317a3.

Revalidação só no delta 5187e992..fda317a3 (`forge-check parecer delta docs/reviews/v049-fechar-trava-orfa.md`, lido: no domínio só `bin/forge-fechar` (o `wait` do `fim` trocado pelo laço, mais uma linha de comentário) e `tests/mutantes/v049-fechar-trava-orfa.json` (o `de` do mutante da guarda `:582`); `revalida: sim`). Fora dele nada foi relido; o aprovado anterior (5187e992, e2926078) vale para o resto.

O `fim` agora espera o filho do `em_fundo` com `while kill -0 "$dorme_pid"; do sleep 0.1; done` (`bin/forge-fechar:582`), ainda depois do `kill` e do `trap '' TERM INT HUP` e antes do `rm -f "$trava"` (`:586`): a trava continua saindo só depois do filho. O laço não depende do segundo `wait` que travava sob carga (A1 da QA). O filho que acaba fica zumbi só até o bash o colher durante o `sleep` seguinte; a sonda abaixo mostra o laço saindo logo depois do filho, com os sinais ignorados como no `fim`. Filho que não morre segura a trava, como antes, e é o que ela protege.

O mutante da guarda `bin/forge-fechar:582` em `tests/mutantes/v049-fechar-trava-orfa.json` foi atualizado: o `de` é a linha nova, o `para` (`|| true`) tira a espera, e ele morre pelo teste do filho no `gh pr merge`.

Verificações:
- ci: fda317a3bcbe33a31da960049cb1f0205613533a verde
- leitura do CI: `gh pr checks 1289`, run 47836899672 (headSha fda317a3): suíte 1/10 a 10/10, passos, verificações longas, instalação, catraca, catraca (conferência), teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera deste parecer.
- `python3 -m unittest tests.test_fechar_trava_pr` (FORGE_SUITE_PROCS=1): 19 testes, OK.
- `bin/forge-mutante tests/mutantes/v049-fechar-trava-orfa.json --processos 1`: os 6 mutantes declarados morreram (`:625`, `:627`, `:628`, `:2374`, `:1435`, `:582`).
- `shellcheck bin/forge-fechar`: sem saída.
- sonda: um `sleep 0.5` em segundo plano, `trap '' TERM INT HUP` e o mesmo laço de `kill -0` com `sleep 0.1`: imprime `saiu` em 0,52 s.
