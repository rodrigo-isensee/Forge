---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-log-por-branch
commit: b7627aab83a1d9fc520310aef65aef095ad04fce
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 (PR 1277, MUTANTE-LOG-SOBRESCRITO-ENTRE-AGENTES, E1.688; QA E1.703)

- ci: b7627aab83a1d9fc520310aef65aef095ad04fce verde

`gh pr checks 1277` no head `b7627aab`: todos os checks de suíte (10 partes), `bateria (passos)`, `(python 3.14)`, `(verificações longas)`, `teto de pulados`, `instalação`, `catraca`, `catraca (conferência)` e `bateria (suíte verde, falta parecer)` em `pass`; só `bateria (espera parecer)` pendente, o que espera este parecer (os `skipping` são de push na develop).

## Achados

- A1 (recomendado) bin/forge-mutante:1011 · log da mesma branch vazio ou truncado (queda entre o `O_TRUNC` e a escrita de `head=`/`branch=`) recusa toda rodada seguinte ("2.ª linha: ''"), sem dizer que basta apagar o arquivo; falta mensagem e teste.

## Critério → teste → resultado
O pedido não traz `CA-n`; a obrigação é o cartão MUTANTE-LOG-SOBRESCRITO-ENTRE-AGENTES: cada item grava a prova no log da sua branch e nunca lê nem sobrescreve a de outro.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `--log` grava `head=`, `branch=`, saída e `rc=`; dois itens no mesmo TMPDIR têm logs distintos | `test_dois_itens_com_o_mesmo_tmpdir_gravam_logs_distintos_cada_um_com_a_sua_prova` | duas branches, mesmo TMPDIR; formato lido pelo `entrega --mutantes` | passou; na base cai (asserção) |
| Nome sanitizado igual (`melhoria/a-b` x `melhoria-a/b`) recusa e deixa o log intacto | `test_log_de_outra_branch_com_o_mesmo_nome_sanitizado_recusa_e_fica_intacto` | colisão do `[^A-Za-z0-9._-]`; log byte a byte igual | passou; na base cai |
| HEAD sem branch recusa, sem rodar nem gravar | `test_head_sem_branch_recusa_sem_rodar_nem_gravar` | HEAD destacado; TMPDIR vazio | passou; na base cai |
| Link simbólico no lugar do log recusa, sem escrever no alvo | `test_link_simbolico_no_lugar_do_log_recusa_e_nao_escreve_no_alvo` | link na leitura; alvo intacto | passou; na base cai |
| Link criado entre a conferência e a gravação não é seguido | `test_gravar_o_log_nao_segue_link_simbolico_criado_depois_da_conferencia` | janela TOCTOU, `com_log` direto | passou; na base erro (API ausente) |
| `--log` sem SPEC recusa | `test_log_sem_spec_recusa` | rc 2 | passou; na base cai |
| Sem `--log`, nenhum log de prova | `test_sem_log_a_rodada_nao_grava_log_de_prova` | TMPDIR vazio | passou; passa na base (controle negativo, morre no M8) |

## Cenários e resultado real

Vermelho antes do verde (`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 6783ca1b50ccfa2f04cdfb59ebdb4e2fe2797285 --modulos test_forge_mutante_log_branch`, saída 0):
```
vermelho: base=6783ca1b50cc head=b7627aab83a1 módulos=test_forge_mutante_log_branch (restrito por --modulos)
revertidos à base: bin/forge-mutante, bin/forge-testes, changelog.d/v049-mutante-log-por-branch.md
mantidos no HEAD: tests/mutantes/v049-mutante-log-por-branch.json, tests/test_forge_mutante_log_branch.py, tests/test_testes_tocados.py
... (cinco "prova (asserção)", um "prova (API ausente)")
contagem: não prova (passa na base)=1; prova (API ausente)=1; prova (asserção)=5
```
Nenhum teste cai no HEAD. O verde no head: `python3 -m unittest tests.test_testes_tocados.MapaCobreOQueOsTestesLeem tests.test_forge_mutante_log_branch` = 13 testes, OK (o mapa em `bin/forge-testes` é a linha que o teste de mapa exige).

Mutantes (nenhum rodado nesta máquina; lido o log do autor `forge-mutantes-melhoria-v049-mutante-log-por-branch.log`, `head=b7627aab...`, `branch=` certa, `rc=0`, spec sha `22bb3108...`): M1 a M8 `morreu`; M7 morre por erro do teste declarado (passa sem o mutante). O CI não grava log de mutante: a evidência é a do autor, no mesmo head.

Guardas novas do diff x mutante (conferido linha a linha):
- `if not branch` (HEAD sem branch) = M1; `O_NOFOLLOW` na leitura = M2; `dono != [branch=...]` = M3; `O_NOFOLLOW` na gravação = M4; `isinstance(log, str)` = M5; `args.log and not args.spec` = M6; `if log:` = M7; `if args.log else None` = M8.
- Sem mutante e sem teste próprio: `except RuntimeError` do `git symbolic-ref` (cai no mesmo ramo do M1) e a mensagem de erro de abertura em `com_log` (coberta pelo teste do M4). Nenhuma condição Python fica sem mutante que importe; sem achado bloqueante.

Bordas sondadas à mão em repositório descartável (`python3 -I bin/forge-mutante spec --log`, TMPDIR próprio):
- Log do mesmo nome com 0 linhas ou 1 linha (truncado): rc 2, "não é da branch melhoria/x (2.ª linha: '')", nada executado, log não tocado (o A1: a recusa é correta, mas não orienta).
- Log completo da mesma branch: reusado e sobrescrito com `head=` novo, `branch=` e `rc=0`.
- Nome sanitizado igual, link, HEAD sem branch: cobertos por teste (tabela).
- Caso de borda faltante: log truncado (A1), sem teste; nenhum outro sondado.

Testes que o diff alcança: `test_forge_mutante_log_branch` (7 casos acima) e `MapaCobreOQueOsTestesLeem`; o resto da suíte é do CI do head (verde).
