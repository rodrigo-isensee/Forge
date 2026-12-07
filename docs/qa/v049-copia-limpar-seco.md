---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-limpar-seco
commit: 5e65c87f66245b100b31b08667699e8272d20727
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 copia limpar --seco (E1.775, PR 1290)

- ci: 5e65c87f66245b100b31b08667699e8272d20727 verde

## Critério → teste → resultado
Obrigação: `COPIA-LIMPAR-SECO` (a mesma conferência do limpar, sem apagar nem renomear; sai 0 se sairia, 2 com o motivo) e a refatoração `avaliar`/`apagar`, que não muda o limpar sem `--seco`.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| --seco diz que sairia e não muda nada (retrato com inode, tamanho e mtime da cópia e do `.git` de origem); o limpar seguinte concorda | `Limpar.test_seco_diz_que_sairia_sem_apagar_e_o_limpar_concorda` | clone limpo, na origem | passou |
| worktree: segue ligada (`worktree list` e pasta em `.git/worktrees`) | `Limpar.test_seco_na_worktree_sairia_e_ela_segue_ligada` | worktree | passou |
| cópia com trabalho (arquivo novo, stash, commit fora da origem): sai 2 com o motivo, sem "sairia", árvore intacta | `Limpar.test_a1_seco_com_trabalho_diz_o_motivo_de_ficar_e_nada_muda` | 3 classes de sujeira | passou |
| PR aberto: motivo do limpar | `Limpar.test_seco_com_pr_aberto_diz_o_motivo_do_limpar` | item não acabou | passou |
| nome hostil (branch e pasta): sem shell, saída com repr | `Limpar.test_a10_seco_com_nome_hostil_nao_roda_shell_e_mostra_com_repr` | caracteres especiais | passou |
| --seco fora do limpar: recusa 2, nada criado | `Limpar.test_seco_fora_do_limpar_e_recusado` | modo errado | passou |
| limpar sem --seco: mesmas recusas e códigos | os 138 testes existentes do módulo (`Limpar`, `Projeto`, `Recusa`...), todos verdes no head | n/a | passou |

## Cenários e resultado real
- Módulo inteiro no head: `python3 -m unittest tests.test_forge_copia`: `Ran 144 tests ... OK` (FORGE_SUITE_PROCS=1).
- Vermelho: `bin/forge-testes --vermelho 0577bd10b2438eba02c0b9a307a469db94f823be --modulos test_forge_copia`: `vermelho: base=0577bd10b243 head=5e65c87f6624`; `contagem: não prova (passa na base)=138; prova (asserção)=6`. Os 6 testes novos caem na base e passam no head; nenhum cai no head.
- Retrato antes e depois: o helper `arvore` compara inode, tamanho e mtime dos caminhos da cópia e do `.git` de origem em todos os casos de `--seco` (0 e 2); qualquer apagar ou renomear o derruba.
- Mutantes declarados (`bin/forge-mutante tests/mutantes/v049-copia-limpar-seco.json`, rc=0): as 4 guardas morreram: `bin/forge-copia:407` (recusa do motivo no --seco), `:410` (o --seco nunca chega ao apagar), `:412` (texto da cópia de item com repr), `:433` (--seco fora do limpar). Specs editadas pelo diff (`v049-copia-caminho-real.json`, `v0479-limpeza-fim-item-2.json`, alinhadas ao `avaliar`) rodadas também: 8 de 8 e 8 de 8 mortos, rc=0.
- `bin/forge-mutante --cobertura --base 0577bd10...`: toda condição mudada coberta por mutante declarado (as 4 do arquivo novo mais as 2 specs editadas), rc=0.
- Acessibilidade e E2E: n/a (ferramenta de linha de comando).

## Observação
O `forge-testes --vermelho` imprime uma linha por teste; a prova está na contagem final.
