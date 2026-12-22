---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-publica-marca
commit: 9d9050ca33da15b6a2b1afa50b6b293bc68b6d7d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049-versao-publica-marca (PR-1c2, PR 1652), volta 1

- ci: 9d9050ca33da15b6a2b1afa50b6b293bc68b6d7d verde
Lido do `gh pr checks 1652` no head: todos concluídos e verdes (bateria em 10 partes, `mutação (specs do diff)` das duas specs, instalação, pareceres), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por desenho. O run é o `50969408240`, do sha do head.

Reteste dos achados do parecer anterior (3be021579, reprovado por A1 a A3):
- A1 (sem tag anterior pula a marca): fechado. `test_sem_tag_anterior_nao_posta_nem_mede` executa o passo; o mutante N3 (`[ -n "$anterior" ]` por `true`) está na spec -2.
- A2 (escolha da tag anterior): fechado. O passo agora toma a maior tag abaixo da atual (sentinela com a própria tag, `sort -V`, `awk`); `test_a_tag_anterior_e_a_maior_abaixo_da_atual` e `test_a_ordem_numerica_vale_sobre_a_lexica` a provam, com os mutantes N4 e N5.
- A3 (mutante para a linha da tag anterior): fechado. N3 a N9 cobrem as linhas novas do diff (condição, ordenação, escolha, marca existente com `exit 1`, `if` da marca, linha exata, POST recusado).
- A4 (testes só liam texto): fechado. A classe `MarcaSemGuardaExecutada` roda o passo com `git` e `gh` falsos, 8 testes.
- A5: foi para as ideias, sem peso neste parecer.

## Critério → teste → resultado
O pedido não traz `CA-n`; as obrigações são as quatro condições e a escrita da ref (ADR 0021, item 4), mais V1.1a e V1.1g e a regra nova da marca existente.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ref só depois do `gh release create`, na ordem | `test_as_quatro_condicoes_vem_nesta_ordem_depois_do_release_create` | ordem | passou; N2 morreu |
| Primeira linha exata `Guarda: não`, sem strip | `test_a_primeira_linha_das_notas_e_comparada_byte_a_byte_sem_strip`, `test_linha_diferente_da_exata_nao_posta` | indentada, espaço | passou; N1 e N8 mortos |
| SemVer antes de virar ref | teste da ordem | versão fora do formato | passou; mutante morreu |
| `sem-guarda-cabe` rc 0; rc 1 e 2 não marcam | `test_sem_guarda_cabe_rc_1_ou_2_nao_posta` | diff toca guarda, falha da conferência | passou |
| Sem tag anterior pula a marca | `test_sem_tag_anterior_nao_posta_nem_mede` | sem tag anterior | passou; N3 morto |
| Tag anterior é a maior abaixo da atual | `test_a_tag_anterior_e_a_maior_abaixo_da_atual`, `test_a_ordem_numerica_vale_sobre_a_lexica` | tag forjada acima, 0.9 contra 0.10 | passou; N4 e N5 mortos |
| Marca existente: job vermelho, sem regravar | `test_marca_ja_existente_deixa_o_job_vermelho_com_ou_sem_guarda` | marca prévia | passou; N6 e N7 mortos |
| POST recusado deixa o job vermelho; POST, nunca PATCH | `test_post_recusado_deixa_o_job_vermelho`, `test_a_linha_exata_com_tudo_junto_faz_o_post_sem_forca_e_sai_com_rc_0`, `test_sem_patch_nem_force_no_passo` | rc do `gh api` | passou; N9 morto |
| Sem permissão nova nem `${{` no `run` | `test_o_job_segue_sem_permissao_nova` | permissão | passou (guarda negativa, invariante) |

## Cenários e resultado real
Vermelho antes do verde, rodado por mim (`bin/forge-testes --vermelho b673bde27d1e... --modulos test_ci_workflow`):

```
vermelho: base=b673bde27d1e head=9d9050ca33da módulos=test_ci_workflow (restrito por --modulos)
MarcaSemGuardaExecutada.test_a_linha_exata_com_tudo_junto_faz_o_post_sem_forca_e_sai_com_rc_0 · H=ok · B=falha · prova (asserção)
MarcaSemGuardaExecutada.test_a_ordem_numerica_vale_sobre_a_lexica · H=ok · B=falha · prova (asserção)
MarcaSemGuardaExecutada.test_a_tag_anterior_e_a_maior_abaixo_da_atual · H=ok · B=falha · prova (asserção)
MarcaSemGuardaExecutada.test_linha_diferente_da_exata_nao_posta · H=ok · B=ok · não prova (passa na base)
MarcaSemGuardaExecutada.test_marca_ja_existente_deixa_o_job_vermelho_com_ou_sem_guarda · H=ok · B=falha · prova (asserção)
MarcaSemGuardaExecutada.test_post_recusado_deixa_o_job_vermelho · H=ok · B=falha · prova (asserção)
MarcaSemGuardaExecutada.test_sem_guarda_cabe_rc_1_ou_2_nao_posta · H=ok · B=ok · não prova (passa na base)
MarcaSemGuardaExecutada.test_sem_tag_anterior_nao_posta_nem_mede · H=ok · B=ok · não prova (passa na base)
MarcaSemGuardaNaRelease.test_a_chamada_e_post_com_a_ref_pelo_shell_e_sem_interpolacao_no_run · H=ok · B=falha · prova (asserção)
MarcaSemGuardaNaRelease.test_a_primeira_linha_das_notas_e_comparada_byte_a_byte_sem_strip · H=ok · B=falha · prova (asserção)
MarcaSemGuardaNaRelease.test_as_quatro_condicoes_vem_nesta_ordem_depois_do_release_create · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=59; prova (asserção)=8
```

Os três da classe nova que passam na base são testes negativos (a base não tem o passo e, portanto, nada posta); o que os faz cair é o mutante, não a base: N3 (sem tag anterior), N8 (linha exata) e os mutantes de `sem-guarda-cabe` da spec 1.

Mutação: vale o job do CI no mesmo sha (`mutação (specs do diff)` das duas specs, verde no run `50969408240`, head `9d9050ca`), por decisão do pedido. A rodada local do `bin/forge-mutante` ficou sem veredito (semáforo da máquina acima do teto, "Nada foi executado"). Reconferi à mão, numa cópia, a classe nova contra os mutantes que eu havia somado, adaptados à linha nova:

```
base                        OK (8 testes)
sem a sentinela da tag      FAILED (failures=4)   morreu
head -n 1 no lugar do awk   FAILED (failures=4)   morreu
[ -n "$anterior" ] -> true  FAILED (failures=1)   morreu
```

Os 3 mutantes próprios morrem. Conferência do diff da volta: `release.yml` (marca existente com `exit 1` antes de qualquer `exit 0`; tag anterior como a maior abaixo da atual, como `tag_anterior` do forge-changelog), spec -2 e testes; nenhuma linha de guarda mudada sem mutante.
