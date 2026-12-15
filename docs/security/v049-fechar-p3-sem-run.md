---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-p3-sem-run
commit: 0660eb88b6e532dfed920fbb2cbf5135da171e53
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2234, PR 1495)

- ci: 0660eb88b6e532dfed920fbb2cbf5135da171e53 verde

`gh pr checks 1495` no head 0660eb88: 26 concluídos em pass (suíte 10/10, bateria python 3.14, instalação, catraca, mutação das quatro specs do diff), 5 em skipping (os jobs só de push na develop e a cobertura) e só `bateria (espera parecer)` pendente, que espera os pareceres. `tests/test_fechar_p3_sem_execucao.py` local: 4 testes OK.

Gatilhos: controle do fluxo de promoção (portão de CI antes do merge na homolog, `R-FLUXO`).

## Achados

## Sondas

## Detalhe
**Carência só fora do topo (pedido do brief):** `bin/forge-fechar:1634` liga a carência só com a 1.ª leitura vazia e o 4.º argumento presente e diferente do sha da marca; `:1873` passa o topo da develop lido no P1 (`remoto_exato`), e `--promover` só aceita sha de 40 hex minúsculo (`:291`), então sha abreviado não cria diferença falsa com o topo. Marca no topo: prazo inteiro e `pendente` (`:1648`), parada no P3; provado por `test_marca_no_topo_sem_execucao_espera_o_prazo_como_antes` (rc 1 após o `--espera-ci` inteiro, sem ramo de promoção). Execução que aparece na carência devolve o prazo inteiro (`:1636`), e lista vazia depois de uma cheia não religa a carência: o desvio é sempre para a espera maior.

**A carência não dispensa o CI verde:** `sem_execucao` só tem o efeito do `cancelado` (P3 segue com `p3_cancelado=1`); o P6 roda sempre `checks_do_head_verdes` (`:1927`) sobre os check-runs do commit da marca, com os exigidos (`CHECKS_EXIGIDOS` e os do ruleset da homolog) em `completed/success` na execução mais recente fora de skipped e todo outro check-run verde (FECHAR-NUNCA-AUTO). O `p3_cancelado=1` só tira da conta a execução falha superada por outra mais nova do mesmo nome (`:1269`); um exigido que fica só com skipped conta como ausente, e o P6 espera e para. Sondas locais (gh e git falsos do `test_fechar`, P3 em `sem_execucao`): exigido `bateria` em failure no P6 → rc 1, `parou no passo P6 ... terminou em failure`; `bateria` failure superada por skipped → rc 1, `lida: ausente`; `bateria` in_progress → rc 1 após o `--espera`. Nas três, nada promovido.

**Execução de push que aparece depois da carência:** se o GitHub criar tarde o run de push da marca e ele falhar num job só de push (a `checagem rápida (push na develop)`, skipped no PR), o `:1269` o descarta, como já fazia no cancelado (E1.13). Não há perda de prova: os exigidos do PR rodam a suíte inteira na mesma árvore e têm de estar verdes. Sem ator: ninguém controla o atraso do GitHub, e o ganho seria nulo.

**Estado não herdável:** `p3_cancelado` nasce 0 no script (`:135`) e só o P3 o liga; o ambiente não o injeta. O piso de intervalo 0 (carência imediata) existe só com `FORGE_FECHAR_TESTE=1`, como antes, e o P6 segue como portão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas em Python com o ambiente de teste do próprio repositório, sem rede. Sem varredura de segredos nem SAST: o delta não traz configuração, dependência nem segredo.
