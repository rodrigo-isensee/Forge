---
tipo: qa
contrato: 1
pedido: release-0.49.1
branch: melhoria/v049-marca-0491
commit: 2237d0f5dbc63cedcf72d544a8c9a30d70771f45
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: release-0.49.1 (PR 1271, marca da 0.49.1 e a leva inteira contra a main)

- ci: 2237d0f5dbc63cedcf72d544a8c9a30d70771f45 verde

Escopo: `origin/main..2237d0f5` (222 commits, 182 arquivos). Só leitura e conferência dos pareceres de QA da leva; nenhuma suíte nem mutação local (suíte e mutantes no CI, ordem do brief).

## Critério → teste → resultado
O critério (E2.2): cada um dos 23 itens do CHANGELOG da 0.49.1 (5 em Alterado, 18 em Corrigido) tem teste que cai sem ele e mutante declarado. Há 23 pareceres de QA novos em `docs/qa/` na leva, um por item, todos `aprovado`, com `bugs_criticos` e `bugs_altos` 0.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 21 itens com código de controle (afetados-sem-aviso, catraca-guarda-mutante, catraca-pr-texto-rotulo, classe-t-contra-ci, dono-fifo, entrega-ancestral-pareceres, entrega-revalidacao, fechar-2b-head-rotulo, fechar-faixas-locale, folga-anon-kernel, gc-auto-no-commit, hook-cita-trecho, hook-prazo-registro, isolamento-prova-falsa, medir-maquina-relogio, mutacao-diaria, mutante-casos-de-borda, mutante-semaforo-real, prepush-rc3, recibo-hook-turno, selar-premissas) | cada parecer registra o `vermelho` (o teste cai sem o código) e a saída dos mutantes; spec em `tests/mutantes/` (v049-*, mais lote-s1-scripts e prepush-projeto-trava-3 para a mutação diária) | vazio, limite, FIFO, locale, relógio no futuro | passou |
| ci-validate-pino (CI) | `tests/test_ci_validate_pino.py`, M1 a M8 em `v049-ci-validate-pino.json` | rc 0, 1 e 2; aviso de bin/ | passou; vermelho não executável no sandbox (só uid 0), coberto pela mutação (um mutante por guarda) |
| entrega-envia-antes (só teste) | os testes da entrega usam o `origin` nu local | n/a | passou; sem código de produção no diff, vermelho e mutante não se aplicam (justificado no parecer do item) |
| CI do head | `gh pr checks 1271`: suíte 10/10, instalação, pareceres, passos, catraca, catraca (conferência), verificações longas e teto de pulados, todos `pass` | n/a | passou; só `bateria (espera parecer)` pendente, o check que espera este parecer |

## Cenários e resultado real
- Conferência por leitura: 23 pareceres da leva com `parecer: aprovado`, zero crítico e zero alto aberto; 21 citam o vermelho, 1 justifica por que não o executou (ci-validate-pino) e 1 justifica que o vermelho não se aplica (entrega-envia-antes, só teste).
- Os 28 arquivos `tests/mutantes/v049-*.json` da leva cobrem os itens com código; os mutantes rodam no CI do PR (suíte e catraca verdes no head).

## Vermelho antes do verde
Herdado dos pareceres por item (cada um colou o `vermelho: base=… head=…` do seu head). Não rerrodado aqui por ordem do brief (sem suíte nem mutação local); o CI verde do head prova a suíte inteira no `Revisar-sha`.

## Bugs
Nenhum.
