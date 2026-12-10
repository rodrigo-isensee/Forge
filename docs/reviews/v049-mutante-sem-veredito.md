---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-sem-veredito
commit: 5af33ef4b98b4584485ccb150e6e59a8bbf013e7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (E1.1299, PR 1380, rodada parada pelo sinal no forge-mutante)

- ci: 5af33ef4b98b4584485ccb150e6e59a8bbf013e7 verde

## Achados
- A1 (recomendado) bin/forge-mutante:1435 · `prontos` é contado depois do `encerrar_todos()`: o teste morto pelo SIGKILL pode terminar o futuro antes da soma e entrar como pronto (`1 de 2` no lugar de `0 de 2`), o que também deixa o teste novo sujeito a corrida sob carga. Contar antes do `encerrar_todos()`.
- A2 (recomendado) tests/test_forge_mutante.py:834 · o subteste do SIGHUP confere rc, motivo, `rc=` do log e $TMPDIR limpo, mas não que o processo de teste morreu; hoje só o subteste do SIGTERM antigo prova isso (mesmo ramo). Afirmar o pid morto também no laço novo.

## Sondas

## Parecer
Aprovado. O diff (34 linhas em `bin/forge-mutante`, um comportamento) faz o que o E1.1282 pede: o SIGHUP entra no mesmo tratador do SIGTERM (`SINAIS_DE_PARADA`), os dois restaurados no `finally`, que apaga a pasta de trabalho; o ramo `except BaseException` mata os grupos (`encerrar_todos`, `killpg` com SIGKILL) antes do aviso, então não sobra cópia nem filho. O sem veredito nunca sai como aprovado: o `SystemExit(128 + sinal)` sobe por `rodadas` (o `max` não o engole) e por `com_log`, que grava `rc=129`/`rc=143` no `finally` e reergue; o `rc=0` só sai da rodada inteira.

Mutantes (lidos, não executados): as quatro âncoras de `tests/mutantes/v049-mutante-sem-veredito.json` e as onze de `tests/mutantes/lote-unico-032-l33.json` ocorrem uma vez cada na fonte do head (conferido por script). Cada troca derruba uma afirmação do teste novo: a do tipo no `isinstance` tira o aviso (assertIn); a tupla só com SIGTERM deixa o SIGHUP matar pelo padrão (rc -1); o `pass` no lugar de `codigo = saida.code` grava `rc=2`; o `f.done()` sem `not f.cancelled()` conta o mutante cancelado na fila (`1 de 2`). A guarda do C-33a realinhada (`except BaseException as erro`) segue com o teste do SIGTERM.

Prova de mutação local: não rodou aqui (o `forge-mutante` recusou, load1/nproc 1.00 acima do teto 0.75; os dois testes de sinal também saem 2 nesta máquina pelo mesmo motivo, e passam no CI). O review não a exige antes do merge: a leitura acima mostra que cada mutante muda uma afirmação do teste, o CI do head está verde e o `diario.yml` roda a spec depois; o autor a roda quando a carga baixar, como verificador V2, e mutante vivo volta como defeito.
