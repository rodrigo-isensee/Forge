---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-changelog-versao-valida
commit: b5f7c29c362befc7281681df2c340e5555c0d7bb
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 CHANGELOG-RELEASE-VERSAO-VALIDA (E14.22), volta 1, delta 410c1875..b5f7c29c

- ci: b5f7c29c362befc7281681df2c340e5555c0d7bb verde

Delta lido: `[0-9]` no lugar de `\d` nas linhas 181, 200, 202 e 272 de `bin/forge-changelog`, 3 testes de algarismo não ASCII, mutantes M5-M7 e o M3 do v047 realinhado. A1 da volta anterior (dígito Unicode driblava a recusa de zero à esquerda) e A2 (comentário no teste do caso aceito) resolvidos. A data da linha 208 tem a mesma falha e já é cartão (CHANGELOG-DATA-ASCII), fora do delta.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: release com dígito não ASCII (`0.4.٠٩`, `１.０.０`) para no formato | Release.test_versao_com_digito_nao_ascii_e_recusada_sem_mexer | arábico-índico e largura total | passou; vermelho na base |
| A1: manifesto com versão não ASCII recusa (falha fechada) | Release.test_versao_atual_com_digito_nao_ascii_recusa_a_release_sem_mexer | atual malformada | passou; vermelho na base |
| A1: `--anexar` com dígito não ASCII recusado | ReleaseAnexar.test_versao_com_digito_nao_ascii_e_recusada_no_formato | versão do anexar | passou; vermelho na base |
| A2: caso aceito 0.10.0 com comentário de guarda | Release.test_versao_maior_com_zero_sem_zero_a_esquerda_e_aceita | dezena com zero | passou; guarda declarada, não prova |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho 410c1875 --modulos test_changelog`):
```
vermelho: base=410c18752ff1 head=b5f7c29c362b módulos=test_changelog (restrito por --modulos)
tests.test_changelog.Release.test_versao_atual_com_digito_nao_ascii_recusa_a_release_sem_mexer · H=ok · B=falha · prova (asserção)
tests.test_changelog.Release.test_versao_com_digito_nao_ascii_e_recusada_sem_mexer · H=ok · B=falha · prova (asserção)
tests.test_changelog.ReleaseAnexar.test_versao_com_digito_nao_ascii_e_recusada_no_formato · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=97; prova (asserção)=3
```
Mutantes (`bin/forge-mutante tests/mutantes/v048-changelog-versao-valida.json --base 410c1875`), saída 0, cada um morto pela asserção do teste declarado:
```
base=410c18752ff16d9057c2940392ef251ccef94543 mb=410c18752ff16d9057c2940392ef251ccef94543 rev=b5f7c29c362befc7281681df2c340e5555c0d7bb
M1 · morreu · bin/forge-changelog:202
M2 · morreu · bin/forge-changelog:233
M3 · morreu · bin/forge-changelog:178
M4 · morreu · bin/forge-changelog:181
M5 · morreu · bin/forge-changelog:181
M6 · morreu · bin/forge-changelog:200
M7 · morreu · bin/forge-changelog:272
```
Spec v047 (M3 realinhado, `bin/forge-mutante tests/mutantes/v047-changelog-anexar.json`): M1 a M8 morreram (M3 em :272). As 4 linhas de guarda mudadas (181, 200, 202, 272) têm mutante.
