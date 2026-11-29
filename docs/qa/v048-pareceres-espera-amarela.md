---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-pareceres-espera-amarela
commit: 3d77cc5cef8668d23c86444efb9dcb363b1cf6c9
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 (PR 1031, PARECERES-ESPERA-AMARELA, E14.522, 1ª rodada completa)

- ci: 3d77cc5cef8668d23c86444efb9dcb363b1cf6c9 vermelho (run 46298151182: "suíte (python 3.12, parte 5/5)" e "bateria" em failure; o resto verde fora `bateria (pareceres)` e `catraca`, que esperam parecer)

## Achados
- A1 (bloqueante) tests/test_catraca.py:4938 · CI do Revisar-sha vermelho, reproduzido local: o README.md do teste de documentação derruba test_reval_delta.Guarda.test_caminho_de_texto_so_e_citado_como_a_lista_conhece ("2 linhas, a lista diz 1"); troque por caminho de TEXTO já listado ou atualize a lista da guarda.
- A2 (recomendado) tests/test_catraca.py:4930 · test_review_desatualizado_e_seguranca_reprovada_de_antes_sai_3 passa na base (`--vermelho`: "não prova"); só o E6 o cobre, junto de outros dois. Afirmar nele o que a base não faz para provar sozinho.
- A3 (recomendado) tests/catraca.py:2158 · concordo com o A2 da segurança: commit e revert dele deixam a árvore igual à revisada e o reprovado sai espera; falta o delta líquido (`git diff --name-only`) e um teste do par.

## Critério → teste → resultado
O pedido não tem `CA-n` em docs/ux; as obrigações são as do brief (E14.491) e os mutantes E1 a E7.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| reprovado de commit anterior com volta do autor fora de pareceres e quadro: rc 3 | test_seguranca_reprovada_com_volta_so_em_teste_e_review_ausente_sai_3, test_reprovado_com_volta_so_em_documentacao_sai_3 | volta só em teste (fora do domínio), só em texto | passou (A1: o de documentação derruba a guarda de citações) |
| review desatualizado e segurança reprovada de antes: rc 3 | test_review_desatualizado_e_seguranca_reprovada_de_antes_sai_3 | portão ausente junto | passou (não prova na base: A2) |
| reprovado do head segue rc 1 | test_reprovado_que_cita_o_head_sai_1, test_reprovado_do_codigo_de_agora_segue_1 | `commit:` igual ao head, 40 e abreviado | passou |
| `commit:` fora da branch: rc 1 | test_reprovado_de_commit_fora_da_branch_sai_1 | fora da história | passou |
| código só pelo merge da base: rc 1 | test_reprovado_com_so_merge_da_base_depois_sai_1, test_reprovado_com_base_trazida_e_comparacao_que_falha_nao_e_espera | merge e commits da base | passou (o primeiro guardado pelo M9) |
| falha do git: rc 1 | test_volta_do_autor_com_git_que_falha_e_defeito | rev-parse, merge-base, log com código 128 | passou |
| `commit:` fora do formato não chega ao git | test_commit_do_parecer_fora_do_formato_nao_chega_ao_git | opção `--all` | passou |

## Cenários e resultado real
- CI do head 3d77cc5c (check-runs do commit): a parte 5/5 da suíte falhou em test_reval_delta (A1), job 141456803815. O mesmo teste, rodado local no 3d77cc5c, falha com a mesma mensagem. Review e segurança registraram o mesmo A1.
- Local: `python3 -m unittest tests.test_catraca tests.test_ci_local`: Ran 541 tests, OK.
- Vermelho: `bin/forge-testes --vermelho dd5bbbeb11ff463770067f6e0df58089b158102c --modulos tests.test_catraca --prazo 1200`, rc 0, abre com `vermelho: base=dd5bbbeb11ff head=c05917daefe8 módulos=test_catraca` (o head local já tinha os 2 pareceres; o código é o do 3d77cc5c): 7 provam (2 por API ausente, 5 por asserção); 2 passam na base (test_reprovado_com_so_merge_da_base_depois_sai_1, guardado pelo M9; test_review_desatualizado_e_seguranca_reprovada_de_antes_sai_3, A2).
- Mutação: `bin/forge-mutante tests/mutantes/v048-pareceres-espera-amarela.json --processos 2`: rc 0, E1 a E7 `morreu`. `bin/forge-mutante tests/mutantes/v048-bateria-pareceres-amarela.json --processos 2`: rc 0, M1, M2, M3, M5, M6, M7, M8 e M9 `morreu` (M2, M5 e M9 realinhados).
- Sem skip novo; sem acessibilidade nem E2E (controle de CI).
