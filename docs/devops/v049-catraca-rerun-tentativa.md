---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-rerun-tentativa
commit: 05079fcf7f3c8bc9699f1466dbe70ff7a97c06f8
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-05
---
# Review de devops: v049-catraca-rerun-tentativa

## Parecer
Aprovado. Sem achado. Instância revisora, não a autora (E1.391).

- ci: 05079fcf7f3c8bc9699f1466dbe70ff7a97c06f8 verde
- CI e Catraca do head 05079fcf concluídos com success (`gh run list`); na primeira tentativa a expressão nova passa (tentativa 1 = 1).

## Detalhes
- `.github/workflows/catraca.yml`, job `conferencia`: `outputs.tentativa: ${{ github.run_attempt }}` é expressão de contexto `github` em saída de job, válida. Não passa por `run:`.
- Job `catraca`: `needs: [conferencia]` já existia, então `needs.conferencia.outputs.tentativa` resolve. As duas expressões entram só por `env:` (`TENTATIVA_DA_CONFERENCIA`, `TENTATIVA`); o `run:` usa variáveis de shell entre aspas, sem interpolação de entrada não confiável.
- `permissions: {}` do agregador, `if: always()`, `timeout-minutes`, o nome do check `catraca${{...}}` e os SHAs de ações ficam intactos. Sem `continue-on-error`, check desligado ou teste pulado (R-VERIFY).
- Comportamento. Em `pull_request` na primeira tentativa, as duas tentativas valem 1 e passa. Rerun da rodada inteira: os dois jobs rodam de novo e as tentativas coincidem. Rerun só do agregador: a conferência mantém o `success` e a saída da tentativa anterior, mas `github.run_attempt` sobe, então difere e sai vermelho com a mensagem "reexecute a rodada inteira". Saída vazia ou ausente também difere: falha fechada. Conferência failure, cancelled ou skipped reprova antes, como antes.
- Esse comportamento de rerun parcial (saídas preservadas, `run_attempt` incrementado) é do GitHub Actions e não foi reproduzido aqui: não há rerun nesta noite (R-CUSTO). A prova é a execução do passo em bash por `RerunParcialNaoRepoeVerde`.
- Testes: `python3 -m unittest tests.test_catraca_rotulo_nao_cancela` rodou 15 testes, OK, incluindo os 4 de `RerunParcialNaoRepoeVerde` (RT-M1 e RT-M2). O helper recusa expressão fora das conhecidas.
- Lacuna de ferramenta: `actionlint` e `zizmor` ausentes na estação (`which` sem resultado); o diff de 10 linhas foi revisado à mão e a validação fica ao CI. Quem instala é `scripts/preparar-estacao.sh`.
- Mudança em `.github/` protegido: pede o rótulo `afrouxa-regra` do dono se a catraca da base a tratar como afrouxamento (o diff só endurece), e o envio do workflow é do dono (token do bot sem escopo `workflow`); avisar o `tech-lead`.

## Custo e rollback
Sem minuto, job ou recurso novo (R-CUSTO). Rollback: reverter o commit 05079fcf; a catraca volta a aceitar o verde velho da conferência no rerun parcial.
