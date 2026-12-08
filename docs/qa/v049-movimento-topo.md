---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-movimento-topo
commit: 9861e1e93f47401fce034e302b1bffbdabc9d500
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 MOVIMENTO-TOPO (PR 1320, cartão B3)

Código testado: `9861e1e` (diff contra `d818a60`: `bin/forge-check`, `tests/test_sobreposicao_quadro.py`, `tests/mutantes/v049-movimento-topo.json`, fragmento de changelog). Cópia própria `~/.forge-contrib/wt/v049-movimento-topo-qa-engineer`, sem alteração de código.

- ci: 9861e1e93f47401fce034e302b1bffbdabc9d500 verde

## Critério → teste → resultado
| Critério (brief E1.968) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `--topo` põe a linha logo depois do cabeçalho e do separador | `MovimentoTopo.test_ataque1_topo_poe_o_cartao_antes_dos_dois_da_coluna` | tabela com 2 linhas | passou |
| Vários na ordem dada, antes dos que já estavam | `test_ataque4_varios_com_topo_mantem_a_ordem_dada_antes_da_fila` | 2 cartões novos + fila | passou |
| Sem `--topo` nada muda (AE8 intacto, byte a byte) | `test_ataque2_sem_topo_a_linha_vai_ao_fim_byte_a_byte` | fim da tabela | passou |
| Histórico grava a mesma linha com e sem `--topo` | `test_ataque5_historico_igual_com_e_sem_topo` | n/a | passou |
| Quadro não perde nem duplica linha | `test_ataque6_cartao_em_duas_secoes...`, `test_ataque7_topo_dentro_da_mesma_coluna_sobe_o_cartao` | ID em 2 seções; mesma coluna | passou |
| Tabela vazia ou ausente segue o caminho de hoje | `test_ataque3_destino_sem_tabela_ganha_a_tabela_com_topo` | seção sem tabela | passou |
| Posição além das linhas não invade a seção seguinte | `test_posicao_alem_das_linhas_para_no_fim_da_tabela` | posição 9 | passou |
| Nada afrouxa | leitura do diff: recusas e conferências antes de gravar intactas; `topo` só muda o índice de inserção | n/a | passou |

## Evidência
- `python3 -m unittest tests.test_sobreposicao_quadro` (FORGE_SUITE_PROCS=1, load1 ~5): Ran 98 tests, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho d818a600ea6a --modulos test_sobreposicao_quadro`: `vermelho: base=d818a600ea6a head=9861e1e93f47`; 5 provam por asserção, 2 por exceção (todos os `MovimentoTopo` novos, exceto o de "sem --topo", que é regressão e passa na base por desenho); `contagem: não prova (passa na base)=91; prova (asserção)=5; prova (exceção)=2`.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-movimento-topo.json`, rc=0: os 4 declarados (guardas `bin/forge-check:6503` e `:6538`) morreram. `--cobertura --base d818a600…` lista só as linhas 6503 e 6538 como "declarado, não provado" (a spec as declara; a rodada acima as prova); sem condição mudada sem mutante.
- CI do head (`gh pr checks 1320`): todos verdes, suíte 10/10 incluída; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, como previsto.
