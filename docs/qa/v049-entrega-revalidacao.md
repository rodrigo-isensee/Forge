---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-revalidacao
commit: 76d5ccb6eca8122a22360943594fc537c71ba2a6
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (E1.643, PR 1267, E1.632 revalidação da entrega)

- ci: 76d5ccb6eca8122a22360943594fc537c71ba2a6 verde

Diff `3f49d844..76d5ccb6` lido: `bin/forge-check` (`revisar_vale_como_desde` novo, `parecer_sobre_o_codigo` com a leva só de parecer, chamador em `cmd_entrega_conferir`), `tests/test_entrega_ancestral_pareceres.py`, as duas specs de mutantes e o fragmento. Sem commit depois do head. `gh pr checks 1267` no head: tudo verde (bateria passos, pareceres, verificações longas, suíte 1 a 10 de 10, instalação, teto de pulados); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. O rótulo `afrouxa-regra` de `bin/forge-check` é do dono e ainda não está no PR: a catraca pendente por isso não reprova (brief E1.643).

## Achados
- A1 (recomendado) bin/forge-check:3965 · a condição `not depois.split()` (parecer sem commit depois de X) não tem mutante nem isenção na spec: o M2 retirado cobria guarda análoga. Declare mutante ou equivalente; o `--cobertura` só olha a linha.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Conserto: volta do autor depois do parecer do portão mantém o anexo (código) | `EntregaDoCodigo.test_volta_depois_dos_pareceres_mantem_o_anexo` | volta em cima do parecer | cai na develop, passa no head |
| Conserto: segunda rodada do portão mantém o anexo | `VoltaDepoisDoPortao.test_segunda_rodada_mantem_o_anexo` | parecer da rodada anterior | cai na develop, passa no head |
| Conserto: portão conta de X, código depois de X segue no escopo e não grava a conferida | `EntregaDoPortao.test_codigo_depois_de_x_segue_no_escopo_do_portao` | código depois de X | cai na develop, passa no head |
| Conserto: ameaças em subpasta depois de X contam de X | `EntregaDoPortao.test_ameacas_do_portao_depois_de_x_conta_de_x` | subpasta do `arquivos:` | cai na develop, passa no head |
| Ataque: reprovado trocado, reprovado apagado, parecer sem brief do papel, papel autor, código no commit do parecer, parecer do autor antes de X | 6 testes `VoltaDepoisDoPortao.test_ataque_*` | veredito, autoria, commit misto | passam na develop e no head |
| Guarda: Revisar-sha antigo conta da conferida; Revisar-sha fora da branch não vira Desde | `test_revalidacao_com_revisar_sha_antigo_conta_da_conferida`, `test_revisar_sha_fora_da_branch_nao_vira_desde` | conferida anterior, commit fora da história | passam nos dois |

## Cenários e resultado real
- Head, só o módulo: `python3 -m unittest tests.test_entrega_ancestral_pareceres` com `FORGE_SUITE_PROCS=1`: 26 testes, OK.
- Vermelho: `bin/forge-testes --vermelho origin/develop --modulos test_entrega_ancestral_pareceres` (rc=0):
  - `vermelho: base=3f49d8441b3a head=76d5ccb6eca8 módulos=test_entrega_ancestral_pareceres (restrito por --modulos)`
  - `revertidos à base: bin/forge-check, changelog.d/v049-entrega-revalidacao.md`
  - `contagem: não prova (passa na base)=22; prova (asserção)=4`; os 4 que provam (H=ok, B=falha) são os do conserto acima. Os 8 restantes do brief (6 de ataque, 2 de guarda) passam em H e B, como o brief previa.
- Mutantes: não rodados aqui, por ordem do brief (rodam no CI). Conferência por leitura e por `bin/forge-mutante --cobertura --base 3f49d844…`: `coberta` para as linhas 3952 (R1, R2, R3), 3965 (R5), 3968 (R6, R7), 12097 (R4) e 4224 (M6 da spec anterior); `isenta` a linha 3962 (`not COMMIT.match(x)`, equivalente justificado: o chamador só passa o `commit:` ancorado, sha40 selado). Cada R1 a R7 aponta teste que existe e que passa no head.
- Retirados da spec do E1.568 (M1, M2, M4, M5, M8): M4 vira R5, M5 vira R6, M8 vira R4. M1 (X ancestral do head) não tem mais linha própria: o `so_pareceres_depois` recusa X fora da história e `test_parecer_sobre_commit_fora_da_branch_segue_fora` segue verde. M2 (sem commit depois de X) migrou para a condição `not depois.split()`, que ficou sem mutante: A1. M3, M6 e M7 permanecem, M3 com o teste ajustado.
