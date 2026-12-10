---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-seco
commit: 99639bd3e1b5355b39fe5a5b5d02ee6d5c1f4005
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 · `forge-copia varrer --seco` (COPIA-VARRER-SECO, E1.800)

- ci: 99639bd3e1b5355b39fe5a5b5d02ee6d5c1f4005 verde

Código testado: e564db6b (PR 1291). Segurança e review não são deste parecer. Sem `docs/ux`: o critério vem do pedido (E1.800) e do desenho `docs/arquitetura/limpeza-clones-velhos.md` (A3, A4, A7, A8, A10).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Lista `sairia`/`fica` por entrada e a árvore não muda | `Varrer.test_lista_sairia_e_fica_e_nada_muda` | inode, tamanho e mtime de wt/, da pasta de fora e do .git da origem | cai na base, passa no head |
| Sem `--seco` ou com destino recusa com 2, nada muda | `Varrer.test_varrer_sem_seco_ou_com_destino_e_recusado_e_nada_muda` | modo sem `--seco`; destino presente | cai na base, passa no head; à mão: rc=2 nas duas |
| Fora de repositório com origin recusa | `Varrer.test_fora_de_repositorio_com_origin_e_recusado` | sem repositório principal | cai na base, passa no head |
| A3 outro repositório fica sem rodar o gh | `Varrer.test_a3_outro_repositorio_fica_sem_rodar_o_gh` | origin diferente | cai na base, passa no head |
| A4 o atalho simbólico nunca é seguido | `Varrer.test_a4_link_nunca_e_seguido` | atalho na entrada e no .git | cai na base, passa no head |
| A7 config fora da lista fica antes de qualquer git | `Varrer.test_a7_config_fora_da_lista_fica_antes_de_qualquer_git` | chave hostil (comando não roda) | cai na base, passa no head |
| A8 protegidos e worktree travada ficam | `Varrer.test_a8_nomes_protegidos_e_worktree_travada_ficam` | `dono-*`, `base`, lock | cai na base, passa no head |
| A8 o principal dentro de wt/ fica | `Varrer.test_a8_o_principal_dentro_de_wt_fica` | principal dentro da pasta | cai na base, passa no head |
| A10 nome hostil sem shell, com repr | `Varrer.test_a10_nome_hostil_sem_shell_e_com_repr` | nome com aspas, `$()`, `-` | cai na base, passa no head |
| Config ilegível fica | `Varrer.test_config_ilegivel_fica` | git config falha | cai na base, passa no head |
| Projeto varre `.forge/wt` | `Varrer.test_no_projeto_varre_a_pasta_forge_wt` | pasta do projeto | cai na base, passa no head |

O brief fala em 8 testes novos; o módulo traz 11, todos provados abaixo (a diferença só soma).

## Execução
- Vermelho antes do verde: `bin/forge-testes --vermelho 29074b2c --modulos test_forge_copia_varrer`, rc=0: `vermelho: base=29074b2cef57 head=e564db6b4380 módulos=test_forge_copia_varrer`; revertidos à base: bin/forge-copia, bin/forge-testes, changelog.d/v049-copia-varrer-seco.md; `contagem: prova (asserção)=11`; os 11 com `H=ok · B=falha`.
- Árvore intacta: o `retrato()` do teste compara inode, tamanho e mtime antes e depois de cada `varrer`; coberto pelos testes acima, que passam no head.
- Mutação: `bin/forge-mutante` nas 3 specs (`v049-copia-varrer-seco.json`, `-2`, `-3`), rc=0, M1 a M22 todos `morreu` (linhas 434 a 523 de bin/forge-copia). `--cobertura --base 29074b2c`: toda condição mudada tem mutante declarado; só avisa `spec editada · tests/mutantes/v049-copia-limpar-seco.json` (M4: o `de` acompanha a nova linha `a.modo not in ("limpar", "varrer")`; confere com o diff).
- CI do head: `gh pr checks 1291` com tudo verde no sha e564db6b (suíte 1 a 10/10, instalação, teto de pulados, verificações longas, catraca); só `bateria (espera parecer)` pendente, que espera este parecer.

## Volta 1: delta e564db6b..99639bd3 (E1.822)
Delta no domínio do QA: `bin/forge-copia` (constante `BLINDADO` no lugar do `-c core.fsmonitor=` em `tomado`, `avaliar` e nos git do varrer e do limpar), `tests/mutantes/v049-copia-varrer-seco-3.json` (M17 a M23) e `tests/test_forge_copia_varrer.py` (3 testes novos). O resto da entrega segue como no parecer anterior.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A7 hook da cópia nunca roda no varrer | `Varrer.test_a7_hook_da_copia_nunca_roda_no_varrer` | `core.hooksPath` da cópia | cai em e564db6b, passa no head |
| A7 idem com o refspec do PR | `Varrer.test_a7_hook_da_copia_nunca_roda_no_varrer_com_refspec_do_pr` | fetch do PR mesclado | cai em e564db6b, passa no head |
| A7 hook da cópia nunca roda no limpar | `Varrer.test_a7_hook_da_copia_nunca_roda_no_limpar` | idem, no limpar | cai em e564db6b, passa no head |

- Vermelho contra e564db6b: `bin/forge-testes --vermelho e564db6b --modulos test_forge_copia_varrer`: `vermelho: base=e564db6b4380 head=99639bd3e1b5`; `contagem: não prova (passa na base)=11; prova (asserção)=3`; os 3 acima com `H=ok · B=falha`.
- Contra a base do pedido (`--vermelho 29074b2c`): `base=29074b2cef57 head=99639bd3e1b5`, `contagem: prova (asserção)=14`, todos `H=ok · B=falha`.
- Mutantes: as 3 specs do varrer rc=0, M1 a M23 todos `morreu`, M23 (`bin/forge-copia:70`, o `BLINDADO`) incluso; `v049-copia-limpar-seco.json` rc=0, M1 a M4 `morreu`. `--cobertura --base 29074b2c`: só linhas `coberta`.
- CI do head: `gh pr checks 1291` no head 99639bd3 (`gh pr view` confere): tudo verde (suíte 1 a 10/10, instalação, teto de pulados, verificações longas, catraca, pareceres, passos); só `bateria (espera parecer)` pendente, que espera este parecer.
- Veredito no head 99639bd3: aprovado, sem achado.
