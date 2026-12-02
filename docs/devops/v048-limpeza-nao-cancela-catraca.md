---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: 7731ecc2efe588d30521d47ade3f782da854dcd0
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-02
---
# Review de devops: Catraca sem cancelamento por concorrência (E14.1395)

## Veredito
Aprovado. Sem bloqueante.

## O que foi conferido
- `.github/workflows/catraca.yml:21-23`: `cancel-in-progress: false`, grupo `catraca-${{ github.ref }}` mantido (um por PR). Em série a rodada em andamento termina; a pendente velha é substituída pela mais nova sem job nem check, então nada fica `cancelled` preso no check obrigatório. A rodada mais nova decide, e a revogação do rótulo ainda vence.
- Nada afrouxa: `permissions`, o agregador `catraca` com `if: always()` e `[ "$CONFERENCIA" = success ]`, a espera por rótulo (falha fechada) e o script da base ficaram intactos. O diff do workflow é só o bloco `concurrency` e o comentário.
- Cancelamento restante: só a `obsoletas.yml`, restrita ao `ci.yml` (teste `test_ha_um_unico_workflow_que_cancela_e_so_o_ci`). Sem `continue-on-error` nem check desligado (`R-VERIFY`). Sem custo novo (`R-CUSTO`).
- O teste falha sem o conserto: `bin/forge-mutante tests/mutantes/v048-limpeza-nao-cancela-catraca.json` deu M1 (volta `cancel-in-progress: true`) morreu e M2 (Obsoletas listando `catraca.yml`) morreu.
- Ajuste em `tests/test_catraca_rotulo_nao_cancela.py`: é o mínimo. Só as asserções do modelo antigo (cancela em `unlabeled`, `edited` e push) viraram as do novo (ninguém cancela; a pendente mais nova decide; a pendente velha é descartada). Os testes `test_labeled_nao_cancela...`, `test_todo_evento_do_pr_cai_no_mesmo_grupo` e a propriedade do último evento seguem como estavam.
- PQ-1 do autor: `python3 -m unittest tests.test_catraca_limpeza_nao_cancela tests.test_catraca_rotulo_nao_cancela` rc=0 (16 testes); também passam `test_espera_amarela`, `test_modelo_ci` e `test_ci_nao_cancela_parecer` (59 testes). Não há PR; a suíte inteira fica para o CI do PR e este parecer não afirma CI verde.
- Ferramentas: `actionlint` e `zizmor` ausentes nesta estação, não rodados (achado de estação; quem instala é `scripts/preparar-estacao.sh`). A mudança é uma linha de YAML.
- Aviso ao `tech-lead`: o PR mexe em arquivo protegido de `.github/` (`catraca.yml`); confira se pede o rótulo `afrouxa-regra`. A mudança não afrouxa a regra: remove um caminho de falha espúria.

## Achados
- A1 (recomendado) tests/test_catraca_rotulo_nao_cancela.py:1 · o docstring do módulo ainda descreve o modelo antigo (só `labeled` não cancela; os demais cancelam); atualizar para "nenhum evento cancela".
- A2 (recomendado) tests/mutantes/v048-rotulo-nao-cancela-catraca.json:9 · a spec do E14.1322 está obsoleta: o `de` (expressão `github.event.action != 'labeled'`) não existe mais e o teste `test_os_demais_eventos_cancelam_a_obsoleta` foi renomeado; `forge-mutante --todas` falharia nela.
