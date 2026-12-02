---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-nao-cancela-catraca
commit: b098de10b367b98842e9449cd472adbee282c6ee
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1352, PR 1133, revalidação da volta 1)

Delta lido: `forge-check parecer delta` de `8a7b1fef..b098de10`, no domínio `.github/workflows/catraca.yml` e `tests/test_catraca_rotulo_nao_cancela.py` (o mutante e o fragmento do changelog ficam fora do domínio). A rodada anterior fica no git (04b70073).
CI (`gh pr checks 1133`, head b098de10): não verde pela regra do dono de 02/12. `bateria` ausente (só `bateria (espera parecer)` pass, que aguarda os pareceres); `bateria (python 3.14)` pass; `catraca` fail (run 46858527244, cancelada pela rodada seguinte). A rodada vigente (46858539513) sai `catraca (espera rótulo)`: o diff toca arquivo protegido e falta o rótulo `afrouxa-regra` do dono. A suíte 1/10 a 10/10 passa. Rodei o teste novo (`tests.test_catraca_rotulo_nao_cancela`, 11 OK).

## Gatilhos
Gatilhos: workflow de CI, check exigido da conformidade (catraca, rótulo do dono, ADR 0008)

## Achados

## Sondas

## Detalhe dos achados
**A1 (rodada anterior, bloqueante): resolvido.** `.github/workflows/catraca.yml:21-22`: grupo único por PR (`catraca-${{ github.ref }}`, que não muda com o head) e só o `labeled` sem `cancel-in-progress`. As rodadas do mesmo PR correm em série, então nenhuma rodada velha termina depois da nova. Sequências conferidas:
- labeled → unlabeled/edited/synchronize: o evento novo cancela L. O agregador de L (`:81`, `always()`) sai vermelho, e U só começa depois de L terminar. O CI deste head mostra isso: o agregador cancelado fecha às 10:11:10 e a conferência seguinte começa às 10:11:13. Os dois caminhos do A1 (rótulo tirado e corpo/título velho) estão fechados.
- S em andamento, depois labeled: L fica pendente e roda depois de S, com o payload mais novo. O rótulo é lido ao vivo pela API, no início da regra.
- labeled sobre uma rodada pendente: substitui a pendente, que é cancelada sem rodar. A rodada que fica é a do evento mais novo e lê o rótulo ao vivo. Se o rótulo vigente faltar, cai na espera (`:66-67`), que só aceita `catraca` anterior vermelho, cancelado ou ausente.
- labeled em andamento, depois outro labeled e depois unlabeled: o unlabeled cancela a rodada em andamento e a pendente.
Não achei sequência, só com eventos do PR, em que um `catraca` verde velho continue valendo. O teste `test_o_ultimo_evento_sempre_e_a_rodada_que_decide` cobre todas as combinações de 3 eventos num modelo da fila. É um modelo: a prova da série no GitHub é o horário do CI citado acima.

**Fora do delta, vai como cartão (G1.2), não como achado.** Uma nova tentativa manual de uma rodada antiga (re-run) usa o payload original (título e corpo velhos). Se for de `labeled`, entra na fila sem cancelar; se for de outro evento, cancela a vigente. Em qualquer dos casos, pode repor `catraca` verde no mesmo head depois de uma edição que reprovaria o texto. Exige permissão de escrita e já existia antes deste PR. Correção proposta (dono `devops-engineer`): o agregador confere `github.run_attempt == 1` ou, pela API, que o título e o corpo atuais batem com os do payload, e sai vermelho se divergir. Esforço: P.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática, o teste novo e a leitura dos runs 46858527244 e 46858539513. Faltaram no ambiente o linter de workflow, o analisador de segurança de workflow e o varredor de segredos (lacuna, sem instalação; R-CUSTO).
