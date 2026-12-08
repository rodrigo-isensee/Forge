---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-apagar
commit: 0acfe874bbe387d21d3f798b639ce01f5f1cfc15
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 (PR 1294, `forge-copia varrer --apagar`, E1.830)

- ci: 0acfe874bbe387d21d3f798b639ce01f5f1cfc15 verde

`gh pr checks 1294` no head 6ce630fd (run 47883417254, headSha conferido): todos os checks passam (suíte 1 a 10, instalação, teto de pulados, passos, pareceres, verificações longas, catraca de conferência); só `bateria (espera parecer)` está pendente, e ele espera este parecer.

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

## Revalidação da volta 1 (E1.854, delta 0ec42a60..6ce630fd)
Só o domínio listado por `forge-check parecer delta`: `bin/forge-copia`, `tests/test_forge_copia_varrer.py`, as specs de mutantes e o fragmento. A1 (filtro do git na janela), A3 (sobra `fica-*`), V1 (sombra com `env -i`, remove com a config do principal) e J11 (commondir da worktree) fechados no head.

Vermelho: `bin/forge-testes --vermelho c3f0ab27 --modulos test_forge_copia_varrer.Apagar`, rc=0:
```
vermelho: base=c3f0ab2791c0 head=6ce630fda6fb módulos=test_forge_copia_varrer.Apagar (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-varrer-apagar.md
contagem: não prova (passa na base)=10; prova (asserção)=12
```
Os 12 testes novos (s1_j1_filtro_na_janela, j3, j4, j5_diff_externo, j5_assinatura_no_stash, j6_rede_na_janela_do_gh, j6_rede_depois_da_releitura, j9, j10, j11_commondir_da_worktree, ambiente_herdado_nao_chega_ao_git_da_sombra, worktree_com_git_para_fora_do_principal_fica) estão H=ok e B=falha. O brief dizia 14; o diff traz 12 (`git diff c3f0ab27..6ce630fd`); os 10 que passam na base são os herdados da 1.ª rodada.

Mutação: `bin/forge-mutante tests/mutantes/v049-copia-varrer-apagar-5.json tests/mutantes/v049-copia-varrer-apagar-6.json`, rc=0, `rev=6ce630fda6fb`: M26 a M40 (15) todos `morreu`; M40 morreu por `(erro)` com o controle verde. `--cobertura --base 0ec42a60b44c`, rc=0: toda linha de guarda mudada sai `coberta`, mapeada em M26 a M40; `spec editada` para `v048-copia-limpar-pr-mesclado.json` e `v049-copia-caminho-real.json` (realinhamento de trecho; não rodadas aqui, ficam no CI de mutação).

Teto do PR (258 linhas de código): o corte sugerido (PR 1 só `conferir_entrada`/`config_da_copia`, 149 linhas; PR 2 o resto) não quebra o A1 em si, mas o PR 1 seria refatoração sem comportamento novo. O fechamento do A1 (`conferida`, `sombra`, `remover`, `principal_confiavel` e a `rede` do PR mesclado) é uma peça só: a sombra sem a releitura, ou o contrário, deixa a janela aberta, e os testes J3, J6 e J11 exigem as duas partes juntas. O teto excedido se sustenta; dividir não adianta.

## Revalidação da volta 2 (E1.893, delta 6ce630fd..0acfe874)
CI do head 0acfe874 (runs 47921248997 e 47921249006, headSha conferido): suíte 1 a 10, bateria, instalação, verificações longas, pareceres e catraca de conferência em `success`. O head remoto avançou depois só com o parecer de segurança (7e512f0f, só docs/security).

Domínio (`forge-check parecer delta`): `bin/forge-copia` (conferência lê o índice pela sombra e deixa a cópia com gitlink 160000; status da sombra com `--ignore-submodules=all`), `tests/test_forge_copia_varrer.py` (2 testes S2) e 4 specs de mutantes. Os achados anteriores já estavam fechados na volta 1; o delta não os reabre.

Vermelho: `bin/forge-testes --vermelho 6ce630fd --modulos test_forge_copia_varrer.Apagar` (FORGE_SUITE_PROCS=1), rc=0:
```
vermelho: base=6ce630fda6fb head=0acfe874bbe3 módulos=test_forge_copia_varrer.Apagar (restrito por --modulos)
tests.test_forge_copia_varrer.Apagar.test_s2_submodulo_depois_da_leitura_do_indice · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_varrer.Apagar.test_s2_submodulo_na_janela_fica · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=22; prova (asserção)=2
```
Mutação, uma chamada por pedido, `--base 6ce630fd`, rc=0 em todas, `rev=0acfe874bbe3`: as specs `-4` e `-6` (M41, M42 e M34 a M40) todas `morreu` (M40 por `(erro)` com o controle verde); `v049-copia-caminho-real-2` (M9 a M13, M12 realinhado) e `v049-copia-limpar-clone-d2` (M1 a M6, M6 realinhado) todas `morreu`. `--cobertura --base 6ce630fd`: as 3 linhas de guarda mudadas (348, 637, 640) saem `coberta` em M42, M40, M41; o resto é `spec editada`.

Furo novo: nenhum. A leitura do índice (`ls-files --stage -z`) vem antes do status e recusa em erro do git (dúvida segura); o gitlink gravado depois da leitura não é descido pelo status e a conferência depois da renomeação o vê (`test_s2_submodulo_depois_da_leitura_do_indice`). Clone e worktree cobertos em `test_s2_submodulo_na_janela_fica`. O teto de 266 linhas é contagem do autor, não rerrodada aqui; o `forge-check pr` confere.
