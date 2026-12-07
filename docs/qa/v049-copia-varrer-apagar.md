---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-apagar
commit: 0ec42a60b44c671fa9b281aace97700c22055bbb
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 (PR 1294, `forge-copia varrer --apagar`, E1.830)

- ci: 0ec42a60b44c671fa9b281aace97700c22055bbb verde

`gh pr checks 1294`: todos os checks do head passam (suíte 1 a 10, instalação, teto de pulados, passos, pareceres, verificações longas, catraca de conferência); só `bateria (espera parecer)` está pendente, e ele espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Apaga a limpa e deixa cada tipo de trabalho (A1) | `Apagar.test_a1_apaga_a_limpa_e_deixa_cada_tipo_de_trabalho` | trabalho não enviado nunca sai | passou; cai na base |
| Escrita durante a consulta ao gh fica (A1) | `test_a1_escrita_durante_a_consulta_ao_gh_fica` | reconferência antes de remover | passou; cai na base |
| `.lixo` que é atalho recusa; atalho para cópia de fora nunca apagado (A4) | `test_a4_lixo_que_e_link_recusa_e_nada_muda`, `test_a4_link_para_uma_copia_de_fora_nunca_e_apagado` | atalho nunca seguido | passou; caem na base |
| Agente vigente, uso recente, agentes.json ilegível ficam (A5) | `test_a5_agente_vigente_e_uso_recente_ficam`, `test_a5_agentes_ilegivel_segura_toda_copia` | 60 min; dúvida segura | passou; caem na base |
| Cópia que suja entre conferência e rename volta ao nome (A5) | `test_a5_escrita_entre_a_conferencia_e_o_rename_volta_ao_nome` | janela do rename | passou; cai na base |
| `.lixo` antigo é terminado e não conta como cópia (A9) | `test_a9_lixo_antigo_e_terminado_e_nao_conta_como_copia` | sobra de varredura interrompida | passou; cai na base |
| Nunca `--force` no worktree remove | `test_nunca_force_no_worktree_remove` | worktree com trabalho | passou; cai na base |
| Segunda varredura ao mesmo tempo sai 2 | `test_trava_segura_outra_varredura` | flock | passou; cai na base |
| `varrer` sem `--seco`/`--apagar` recusa | `Varrer.test_varrer_sem_seco_ou_com_destino_e_recusado_e_nada_muda` | argumentos | passou; cai na base |

## Vermelho antes do verde
`bin/forge-testes --vermelho f56da2dc675b857a5c437079354a8fea5cde622e --modulos test_forge_copia_varrer`, rc=0:
```
vermelho: base=f56da2dc675b head=0ec42a60b44c módulos=test_forge_copia_varrer (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-varrer-apagar.md
os 10 testes de Apagar: H=ok · B=falha ou erro · prova
contagem: não prova (passa na base)=13; prova (asserção)=8; prova (exceção)=3
```
Os 13 que passam na base são testes herdados do `--seco`, que seguem verdes no head (regressão do `--seco` coberta).

## Mutação
`bin/forge-mutante --processos 2 tests/mutantes/v049-copia-varrer-apagar.json` mais as specs `-2`, `-3` e `-4`: 25 mutantes (M1 a M25), todos `morreu`, rc=0; `rev=0ec42a60b44c`.
`bin/forge-mutante --cobertura --base f56da2dc675b857a5c437079354a8fea5cde622e`, rc=0: toda linha de guarda mudada sai `coberta · declarado, não provado` (provado pela rodada acima); a única outra linha é `spec editada · v049-copia-varrer-seco-3.json` (M17 realinhado ao `--apagar`; ele consta na rodada, M17 de `-4`/`seco-3`, e morreu).

## Bordas conferidas
- Cópia que suja entre a conferência e o rename volta ao nome (teste e mutantes).
- Segunda varredura ao mesmo tempo sai 2.
- Nada com trabalho não enviado sai (A1); agente vigente e uso < 60 min ficam (A5); agentes.json ilegível segura tudo.
- Acessibilidade: n/a (CLI, sem UI).
