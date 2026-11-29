---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-forge-testes
commit: 7b2b563bcda696855d6f79e1c12d3af963a07fee
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 E14.369 (AFETADOS-LOCAIS, E14.341), 1ª rodada no 7b2b563b

## Achados
- A1 (bloqueante) tests/test_afetados_catraca_custo.py:121 · o test_forge_testes.py novo casa por convenção com bin/forge-testes e `LimiteLocal.test_testes_do_arquivo_mudado` passa a ver {test_testes_tocados, test_forge_testes}; a suíte do CI (parte 5/5) cai. Ajustar o teste ou o plano.

## CI do head
CI do 7b2b563bcda696855d6f79e1c12d3af963a07fee não está verde: `suíte (python 3.12, parte 5/5)` falhou (`FAILED (failures=1)`) e `bateria` falhou por isso; as demais partes, `bateria (pareceres)`, passos e instalação passaram; catraca (espera rótulo) pass. Por isso não há linha de CI verde neste parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Módulo de teste no diff roda o plano (ele, fecho, varredura de tests/) | test_forge_testes.ModuloDeTesteNoDiff.test_roda_ele_quem_o_importa_e_quem_varre_tests_sem_os_outros, test_o_importador_do_importador_vem_pelo_fecho; Mapa.test_modulo_de_teste_no_diff_roda_o_plano_dele_e_o_apagado_cai_na_completa | varredura por glob e rglob; fecho de 2 níveis | passou |
| Quem cita o caminho entra | test_quem_le_o_arquivo_pelo_caminho_entra | n/a | passou |
| Apagado, fora de pacote: suíte completa; pacote: nome do pacote | test_apagado_segue_na_suite_completa, test_fora_de_pacote_segue_na_suite_completa, test_modulo_de_pacote_roda_pelo_nome_do_pacote | arquivo inexistente; pasta sem `__init__.py` | passou |
| --listar bin/forge-contador e o teste dele dá plano curto | test_listar_com_o_script_e_o_teste_dele_nao_e_a_suite_completa | n/a | passou |
| Realinhamento da M8 e das specs v047 | Mapa, Execucao.test_arquivo_novo_nao_versionado_conta, MapaCobreImportacaoEVarredura; mutantes v047 | n/a | passou |
| Os demais testes que o plano novo põe em jogo | test_afetados_catraca_custo.LimiteLocal.test_testes_do_arquivo_mudado | n/a | falhou no head (A1); passa na base |

## Cenários e resultado real
Vermelho antes do verde (rodado por mim, módulos test_forge_testes e test_testes_tocados):
```
vermelho: base=31ddb406955a head=7b2b563bcda6 módulos=test_forge_testes,test_testes_tocados (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v048-faixa-forge-testes.md, docs/melhoria/faixa-forge-testes.md
tests.test_forge_testes.ModuloDeTesteNoDiff.test_listar_com_o_script_e_o_teste_dele_nao_e_a_suite_completa · H=ok · B=falha · prova (asserção)
tests.test_forge_testes.ModuloDeTesteNoDiff.test_modulo_de_pacote_roda_pelo_nome_do_pacote · H=ok · B=falha · prova (asserção)
tests.test_forge_testes.ModuloDeTesteNoDiff.test_o_importador_do_importador_vem_pelo_fecho · H=ok · B=falha · prova (asserção)
tests.test_forge_testes.ModuloDeTesteNoDiff.test_quem_le_o_arquivo_pelo_caminho_entra · H=ok · B=falha · prova (asserção)
tests.test_forge_testes.ModuloDeTesteNoDiff.test_roda_ele_quem_o_importa_e_quem_varre_tests_sem_os_outros · H=ok · B=falha · prova (asserção)
tests.test_testes_tocados.Mapa.test_modulo_de_teste_no_diff_roda_o_plano_dele_e_o_apagado_cai_na_completa · H=ok · B=falha · prova (asserção)
```
Mutantes (bin/forge-mutante tests/mutantes/v048-faixa-forge-testes.json, rc=0): M1 a M6 morreram. Specs v047 realinhadas (v047-mapa-testes.json e -2.json): M1 a M13 morreram. A checagem --cobertura --base 31ddb406 lista M1, M2, M3 e M5 cobrindo as linhas de guarda mudadas.

Reprodução de A1: rodar test_afetados_catraca_custo.LimiteLocal.test_testes_do_arquivo_mudado (dentro de tests/) falha com `Items in the first set but not the second: 'test_forge_testes'`, o mesmo erro do log do CI.

Bug: ver A1 (alta, responsável: o autor do PR).
