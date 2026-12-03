---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-git-grep-teto
commit: ba74f871906f1a97883b12f973b1bab590d50acf
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v048-git-grep-teto (PR 1150, E14.1473)

- ci: ba74f871906f1a97883b12f973b1bab590d50acf verde

## Critério → teste → resultado
Sem especificação de UX: a obrigação é o contrato do brief (mesma saída do grep antigo, falha fechada, mensagem do tempo esgotado).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesma saída do grep sobre as árvores inteiras (subpasta, nome com glob, só a branch, fora das pastas) | `test_mesma_saida_do_grep_sobre_as_arvores_inteiras`, `test_grep_recebe_so_os_caminhos_que_citam` | caminho com `[a]*`; arquivo que cita só a branch | passou |
| Corte em `GREP_DIRETO_ATE` (até 50: grep direto; acima: por blob) | `test_leva_ate_o_limite_vai_ao_grep_direto_e_acima_dele_por_blob` | leva igual ao limite e limite menos 1 | passou |
| Nenhum blob cita: 1 sem rodar o grep | `test_nenhum_blob_que_cite_da_1_sem_rodar_o_grep` | vazio | passou |
| Falha fechada (rev-list, cat-file, batch-check, lote fora do pedido, conteúdo curto, cabeçalho truncado) | 7 testes `..._da_2` e `LoteDoGit` | resposta truncada ou fora de ordem | passou |
| Pasta ausente, pasta que é arquivo, submódulo | `test_pasta_ausente_na_base_nao_falha`, `test_pasta_que_e_arquivo_da_1_como_o_grep`, `test_submodulo_na_pasta_fica_de_fora` | gitlink; pasta inexistente | passou |
| Mensagem de tempo esgotado sem as opções globais | `TempoEsgotado` (2 testes) | `-C`, `-c`, `--config-env=` | passou |

## Cenários e resultado real
- Revisão do código (sem achado): `tam = len(arvore)//2` vale para sha1 e sha256; só o gitlink é pulado, e o grep também não o lê; um caminho a mais no pathspec (symlink) só é filtrado pelo grep, nunca perde resultado; `:(literal)` protege nomes com glob.
- Vermelho antes do verde (`bin/forge-testes --vermelho 800ed5e4c931512ae015240f29ab4dc00957ef9e --modulos test_forge_check_versoes_citam`): `vermelho: base=800ed5e4c931 head=ba74f871906f módulos=test_forge_check_versoes_citam (restrito por --modulos)`; `contagem: prova (API ausente)=17; prova (asserção)=1`; os 18 com H=ok.
- Cobertura (`bin/forge-mutante --cobertura --base 800ed5e4c931512ae015240f29ab4dc00957ef9e`): toda condição mudada em `bin/forge-check` tem mutante declarado, nenhuma sem.
- Mutantes (`bin/forge-mutante` com as 3 specs do pedido, `--processos 2`): `forge-mutante: pedido=v048 rev=ba74f871906f`, GT-M1 a GT-M23 todos `morreu`, rc=0, nenhum sobrevivente.
- CI do head ba74f871 (`gh pr checks 1150`): suíte em 10 partes, python 3.14, instalação, teto de pulados, árvore provada e catraca (conferência) verdes; `bateria (pareceres)` e `catraca` verdes, rótulo `afrouxa-regra` já posto.
- Pendência do autor (fora do meu domínio): log do pronto sem a linha `head=`.
