---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-prazo
commit: e9b5a1ad156611a3652d46df813a518d06ee8757
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1498, prazo por spec no job de mutantes do diário, E1.2255)

- ci: e9b5a1ad156611a3652d46df813a518d06ee8757 verde
O CI do `commit:` (CI, Catraca e Obsoletas) concluiu em sucesso; o descendente e9f66873 só acrescenta os pareceres de segurança e de devops e também está verde, com `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, como previsto.

## Escopo testado
Diff de 11dd1710 a e9b5a1ad: o passo do job `mutantes` de `.github/workflows/diario.yml` (guarda `command -v timeout`, `timeout 900` por spec, rc 124 nomeado, resumo por spec), o teste `tests/test_diario_mutantes_prazo.py` e a spec de mutantes. O teste extrai o laço do yml e o executa de verdade em bash, com `forge-mutante` falso.

## Critério → teste → resultado
| Critério (obrigação) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Spec lenta sai nomeada, marca falha e o laço segue | `test_spec_lenta_sai_nomeada_e_o_laco_segue` | rc 124 do `timeout`; spec seguinte ainda roda | passou |
| Fatia toda verde sai 0, sem linha de prazo | `test_todas_verdes_saem_zero_sem_linha_de_prazo` | sem falso positivo | passou |
| Mutante vivo não vira prazo | `test_mutante_vivo_continua_vivo_e_nao_vira_prazo` | rc 1 distinto de 124 | passou |
| `--ids` segue como argumento; nome malicioso não executa | `test_ids_seguem_como_argumento_e_nome_malicioso_nao_executa` | `;` e `$(...)` no nome da spec | passou |
| Sem `timeout` no runner, falha fechado antes de rodar spec | `test_sem_timeout_no_runner_falha_fechado` | binário ausente | passou |
| Uma linha `spec <caminho> <n> s` por spec no resumo | `test_resumo_tem_uma_linha_por_spec_com_os_segundos` | 2 specs, 2 linhas | passou |
| Prazo do job (60 min) e matriz (3 partes) ficam | `test_timeout_do_job_e_matriz_ficam` | texto do job | passou |

## Vermelho antes do verde (R-QA)
`bin/forge-testes --vermelho 11dd1710e5362d234700037bc44a5c76d899f15c --modulos test_diario_mutantes_prazo`:
```
vermelho: base=11dd1710e536 head=e9f66873d672 módulos=test_diario_mutantes_prazo (restrito por --modulos)
revertidos à base: .github/workflows/diario.yml, changelog.d/v049-diario-mutantes-prazo.md, docs/devops/v049-diario-mutantes-prazo.md, docs/security/v049-diario-mutantes-prazo.md
contagem: não prova (passa na base)=1; prova (exceção)=6
```
Seis dos sete testes caem na base e passam no head. O sétimo (`test_timeout_do_job_e_matriz_ficam`) passa nos dois por desenho: guarda o que não deve mudar (fronteira de não regressão), sem ser teste de correção. Saída 0 do veredito.

## Mutantes da spec (R-QA)
`bin/forge-mutante tests/mutantes/v049-diario-mutantes-prazo.json` (a primeira tentativa recusou por carga: load1/nproc 1.00, teto 0.75; repetida com a máquina livre):
```
forge-mutante: pedido=v049-diario-mutantes-prazo rev=e9f66873d672 spec=446dd2734611f2cdbc9fbaf1bbf985c8aa1401758a8aace3501e4ee1713607c0
mutante · morreu · .github/workflows/diario.yml:142
mutante · morreu · .github/workflows/diario.yml:148
mutante · morreu · .github/workflows/diario.yml:148
mutante · morreu · .github/workflows/diario.yml:148
mutante · morreu · .github/workflows/diario.yml:150
mutante · morreu · .github/workflows/diario.yml:150
mutante · morreu · .github/workflows/diario.yml:151
mutante · morreu · .github/workflows/diario.yml:149
```
rc=0, oito de oito mortos, nenhum sobrevivente. `--cobertura --base 11dd1710e5362d234700037bc44a5c76d899f15c` lista as oito linhas do diff como cobertas, sem linha de guarda sem mutante. Mutante meu, fora da spec: retirar `rc=0` de `inicio=$SECONDS; rc=0` (rc de uma spec vazando para a seguinte) derruba 2 testes; morreu.

## Execução à mão
`unittest tests.test_diario_mutantes_prazo` (sem `-I`): 7 testes, OK. A suíte inteira não foi rerrodada; vale o CI do head (PARECER-LE-O-CI).

## Janela de carga
Início e fim da rodada lidos em `cpu.stat` do cgroup (sem `cpu.pressure`): a rodada começou com a máquina acima do teto (recusa do `forge-mutante`) e a rodada válida correu com load1/nproc 0.00 e 11.9 GB livres; não houve teste sensível a tempo que falhasse.

## Cenários e resultado real
Acessibilidade e E2E de navegador não se aplicam (workflow de CI). Sem bug aberto.
