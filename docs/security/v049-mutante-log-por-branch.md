---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-log-por-branch
commit: b7627aab83a1d9fc520310aef65aef095ad04fce
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (MUTANTE-LOG-SOBRESCRITO-ENTRE-AGENTES, PR 1277, E1.704)

Gatilhos: controle do Forge (a prova de mutação que o `forge-check entrega --mutantes` aceita, `bin/forge-mutante --log`).

- ci: `gh pr checks 1277` no head b7627aab: suíte 10/10, instalação, bateria e catraca verdes; só `bateria (espera parecer)` pendente, à espera deste parecer.
- rodado aqui: `tests.test_forge_mutante_log_branch` (7 testes, OK) e as sondas abaixo, fora da árvore, com a ferramenta da branch e o `motivo_da_prova` do `bin/forge-check` da branch.
- afrouxa: sim, por A1 (uma rodada parcial passa a ser aceita como a spec inteira).

## Achados
- A1 (bloqueante) bin/forge-mutante:1517 · `--ids` com `--log`: o `só os ids:` (:1281) sai antes do eco no log; o log fica com spec= da spec inteira e rc=0 e o `forge-check entrega --mutantes` aceita a rodada parcial como a spec inteira (S1). Correção: recusar `--log` com `--ids` ou ecoar antes do `escolher`.
- A2 (recomendado) bin/forge-mutante:1517 · `--base` com `--log`: `base= mb= rev=` (:1300) e `fora do diff:` (:1309) ficam fora do log, que esconde que a rodada foi dirigida. Correção: a mesma de A1 (eco desde antes do `dirigir`, ou recusar `--log` com `--base`).
- A3 (recomendado) bin/forge-mutante:1032 · não explorável: entre a checagem (:993) e o `O_TRUNC`, o log de outra branch de nome sanitizado igual é sobrescrito; a prova dela some (a entrega falha fechada pelo head=), sem forjar. Correção: abrir sem `O_TRUNC`, reconferir a 2.ª linha no fd e só então truncar.

## Sondas
- S1 · spec com M1 (morre) e M2 (sobrevive); `forge-mutante tests/mutantes/x.json --ids M1 --log`, depois `motivo_da_prova(log, head, "mutantes", specs)` · espera: motivo "rodada parcial" (recusa) · obtido: rc=0, log sem `só os ids:`, motivo None (aceito); a rodada inteira dá rc=1

## Detalhe dos achados
**A1.** Evidência: `escolher` imprime `só os ids:` em `bin/forge-mutante:1281`, chamado em :1488; o eco no log só começa em `com_log` (:1517). A linha `forge-mutante: pedido= rev= spec=` usa os bytes da spec inteira (:1166), então o `spec=<sha256>` bate com o blob do diff e o `RODADA_PARCIAL` de `bin/forge-check:4280` é a única guarda contra a rodada parcial; com `--log` ela não vê a linha. Caminho: o autor (ou agente) roda só os mutantes que morrem com `--ids` e entrega o log de `--log`, que o `forge-check entrega --mutantes` aceita; o mutante sobrevivente não aparece. É a própria ferramenta que produz a prova enganosa, sem edição à mão. Severidade: média (controle de qualidade do Forge contornado, sem dado nem segredo). Correção mínima: recusar `--log` com `--ids` (`p.error`, como o `--log` sem SPEC em :1447), ou abrir o log antes do `escolher` e do `dirigir`. Teste: o caso da sonda S1 (spec com um sobrevivente, `--ids` do outro, `--log`), esperando recusa ou a linha `só os ids:` no log. Esforço: P. Dono: tech-lead (autor do E1.688).

**A2.** Evidência: `dirigir` imprime `base= mb= rev=` (:1300) e `fora do diff:` (:1309) antes do eco. Hoje o `forge-check entrega` não recusa rodada dirigida (lacuna anterior a este PR, fora do delta: vira cartão), mas o log de prova deixa de mostrar ao revisor quais mutantes não rodaram. Severidade: baixa. Correção: a de A1 cobre. Esforço: P. Dono: tech-lead.

**A3.** Evidência: `log_da_branch` (:993) lê a 2.ª linha com `O_NOFOLLOW` e fecha; `com_log` (:1032) reabre com `O_TRUNC`. Sonda: `log_da_branch()` em `melhoria/a-b` sem log, depois grava-se o log de `melhoria-a/b` no mesmo caminho, e `com_log` o sobrescreve com `branch=melhoria/a-b`. Pede duas branches de nome sanitizado igual rodando ao mesmo tempo; o efeito é perder a prova do outro, que a entrega então recusa pelo head=. Severidade: baixa. Esforço: P. Dono: tech-lead.

## O que resiste (sondado)
- Log de outro item entregue como meu: recusado pela entrega (`a 1.ª linha não é o head entregue`), o head= amarra o log ao commit; o `branch=` não é lido pela entrega, só pela gravação.
- Nome sanitizado igual (`melhoria/a-b` × `melhoria-a/b`): recusa, log intacto (teste da branch).
- Link simbólico no lugar do log: `O_NOFOLLOW` na leitura e na gravação, alvo intacto (testes da branch, inclusive o link criado depois da checagem).
- Link físico no lugar do log apontando para arquivo alheio: recusa pela 2.ª linha, alvo intacto (sonda). Só um arquivo cuja 2.ª linha já é `branch=<a minha>` seria truncado, e esse é o meu próprio log.
- HEAD sem branch: recusa antes de rodar e sem gravar (teste da branch).
- `branch=` forjada pela saída: a 2.ª linha é sempre a escrita por `com_log` antes da rodada, e a última é sempre `rc=` depois dela; a saída da rodada não alcança nenhuma das duas.
- Log forjado à mão (`head=`, `rc=0` escritos por quem entrega): limite anterior e conhecido da prova por log, fora do delta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varredura de segredo, SAST e de workflow fora do PATH (lacuna registrada; o diff não toca workflow nem dependência). Revisão estática de `6783ca1b..b7627aab` e leitura de `motivo_da_prova` e `motivo_da_mutacao` em `bin/forge-check`.
