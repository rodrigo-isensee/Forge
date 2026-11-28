---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-changelog-versao-valida
commit: 410c18752ff16d9057c2940392ef251ccef94543
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 CHANGELOG-RELEASE-VERSAO-VALIDA (E14.22)

- ci: 410c18752ff16d9057c2940392ef251ccef94543 verde

CI do head lido por `gh pr checks`: tudo verde fora `bateria (pareceres)`, que espera os pareceres (suíte 1 a 5 de 5, bateria 3.14, verificações longas, passos, instalação, teto de pulados, catraca e árvore já provada: pass).

## Achados
- A1 (bloqueante) bin/forge-changelog:202 · zero à esquerda se dribla com dígito Unicode: o `\d` das linhas 181, 200 e 202 aceita `٠`; fullmatch X.Y.Z de `0.4.٠٩` é True e a busca de zero à esquerda é False (python3). Usar [0-9] ou re.ASCII e testar.
- A2 (recomendado) tests/test_changelog.py:172 · test_versao_maior_com_zero_sem_zero_a_esquerda_e_aceita passa na base (H=ok B=ok): é guarda contra falso positivo da regex, não prova da mudança; o brief previa 4 testes vermelhos, são 3.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Zero à esquerda recusado (qualquer parte) | test_versao_com_zero_a_esquerda_e_recusada_sem_mexer (0.47.09, 0.07.1, 01.0.0) | parte do meio, patch e maior | passou; vermelho na base |
| Versão <= atual recusada | test_versao_menor_ou_igual_a_atual_e_recusada_sem_mexer (0.3.0, 0.2.9, 0.0.1) | igual (limite) e menor | passou; vermelho na base |
| Versão atual fora de X.Y.Z recusa (falha fechada) | test_versao_atual_fora_de_x_y_z_recusa_a_release_sem_mexer (0.3.0-beta) | atual malformada | passou; vermelho na base |
| 0.10.0 sobre 0.9.9 aceita (sem falso positivo) | test_versao_maior_com_zero_sem_zero_a_esquerda_e_aceita | dezena com zero (0.10.0) | passou; verde na base (guarda) |
| Nada gravado na recusa | `_recusada_sem_mexer`: CHANGELOG, manifesto e fragmento intactos, rc=1 | estado inalterado | passou nos 3 casos de recusa |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho 127904fe0b26aaea736343df90cfae2b52584c65 --modulos test_changelog`):
```
vermelho: base=127904fe0b26 head=410c18752ff1 módulos=test_changelog (restrito por --modulos)
tests.test_changelog.Release.test_versao_atual_fora_de_x_y_z_recusa_a_release_sem_mexer · H=ok · B=falha · prova (asserção)
tests.test_changelog.Release.test_versao_com_zero_a_esquerda_e_recusada_sem_mexer · H=ok · B=falha · prova (asserção)
tests.test_changelog.Release.test_versao_menor_ou_igual_a_atual_e_recusada_sem_mexer · H=ok · B=falha · prova (asserção)
tests.test_changelog.Release.test_versao_maior_com_zero_sem_zero_a_esquerda_e_aceita · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=94; prova (asserção)=3
```
Mutantes (`bin/forge-mutante tests/mutantes/v048-changelog-versao-valida.json`), saída 0, todos pela asserção do teste declarado:
```
M1 · morreu · bin/forge-changelog:202
M2 · morreu · bin/forge-changelog:233
M3 · morreu · bin/forge-changelog:178
M4 · morreu · bin/forge-changelog:181
```
Cobertura (`--cobertura --base 127904fe…`): as 4 linhas de guarda mudadas (178, 181, 202, 233) têm mutante declarado; nenhuma sem cobertura. Borda lida da regex: 0.0.1, 0.10.0 e 10.0.0 não caem no zero à esquerda; patch acima de 9 segue com a guarda anterior (VERSAO-PATCH-ATE-9). Sem manifesto, `versao_atual` devolve None e a release segue (já coberto pelos testes anteriores do módulo).
