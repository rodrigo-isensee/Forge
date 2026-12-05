---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-testes-corte
commit: d1b185949bd4c72024ab0063c1c4e5cea011447c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.188, PR 1180): forge-testes --afetados cumpre o corte; o rc separa vermelho de falta de rótulo

Aprovado no head d1b18594. Sem achado.

- ci: d1b185949bd4c72024ab0063c1c4e5cea011447c verde

## Critério → teste → resultado
| Critério (obrigação do E1.170) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O plano acima de 1.000 testes roda só o núcleo, o teste de custo e os módulos da regra do MAPA que cabem; diz quais ficam para o CI | CorteEDesfecho.test_o_corte_cabe_no_limite_e_diz_o_modulo_cortado | 600 (cabe) e 1000 (não cabe); test_forge nunca entra | passou |
| O corte nunca tira o teste do diff, nem o test_forge | test_o_corte_nunca_tira_o_teste_do_diff | núcleo acima do limite | passou |
| Só falta o rótulo: rc=3 e a linha "espera"; teste vermelho: rc=1 | test_so_falta_o_rotulo_sai_3_e_diz_espera, test_teste_vermelho_sai_1_mesmo_com_a_catraca_so_pedindo_o_rotulo | catraca rc=1 com R-CONFORMIDADE, rc=3 da catraca | passou |
| O que o rótulo não libera (R-CUSTO, NAO_LIBERAVEL, traceback, saída vazia, rc=2) segue vermelho | test_o_que_o_rotulo_nao_libera_segue_vermelho, test_catraca_sem_a_marca_legivel_segue_vermelha | falha fechada: sem marca legível | passou |
| Tudo verde: rc=0 | test_tudo_verde_sai_0 | n/a | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 829e6f41 --modulos test_forge_testes` (rodado por mim, rc=0):
```
vermelho: base=829e6f418125 head=d1b185949bd4 módulos=test_forge_testes (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-testes-corte.md
contagem: não prova (passa na base)=11; prova (asserção)=7
```
Os 7 testes novos de CorteEDesfecho provam (H=ok, B=falha); os 11 que passam na base são anteriores ao pedido.

## Mutantes (45)
`bin/forge-mutante --cobertura --base 829e6f41`: nenhuma condição mudada sem mutante; `--conferir --base 829e6f41`: "o trecho de cada spec do diff está no lugar". Cada spec rodada sozinha, com a carga abaixo de 8, rc=0, todos `morreu`:
- tests/mutantes/v049-testes-corte.json: 8 mortos
- tests/mutantes/v049-testes-corte-2.json: 6 mortos
- tests/mutantes/v048-afetados-catraca-custo.json: 8; -3: 7; -4: 8; -5: 8 (as quatro specs editadas pelo diff)

Total 45, nenhum sobrevivente, nenhum sem veredito.

## Cenários e resultado real
- Plano real com `bin/forge-check` no diff (`bin/forge-testes --afetados --listar bin/forge-check`): "plano de 6261 testes passa do limite local de 1000 ... (1000 testes; a regra do mapa até o limite); 5261 testes ficam para o CI do PR, em 152 módulos cortados: ...". O plano cai para o limite, sem o test_forge, e lista os módulos cortados.
- CI do PR 1180 no head: `gh pr checks 1180` com todos os checks verdes (suíte 1/10 a 10/10, instalação, catraca, teto de pulados, árvore já provada); `cobertura (informativa)` e os de push na develop em skipping.
- Não rodei a suíte inteira (ordem do dono); o CI cobre.
- O semáforo `forge-pesado` não grava no sandbox ("semáforo indisponível"); os mutantes foram um por vez e com a carga conferida antes de cada spec.
