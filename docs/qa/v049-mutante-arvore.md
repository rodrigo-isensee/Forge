---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-arvore
commit: ee59089ec647ec5ca15f3096425388c8fd74b207
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-mutante-arvore (PR 1177, E1.179)

- ci: ee59089ec647ec5ca15f3096425388c8fd74b207 verde

Escopo: `forge-mutante --conferir` sem `--rev` lê a árvore de trabalho (I-074), diff `829e6f41..ee59089e`. Sem especificação de UX: critério = o pedido e as regras do diff.

## Achados
- A1 (bloqueante) bin/forge-abrir-pr:58 · o portão chama `--conferir --base` sem `--rev`; com o I-074 passa a ler a árvore, não o commit do PR (que ele exige igual ao remoto); spec quebrada no commit e corrigida só no disco sai rc 0. Corrigir: `--rev HEAD` na chamada, com teste.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| I-074: sem `--rev`, `--conferir --todas` lê a árvore, e `--rev HEAD` lê o commit | `ConferirTodas.test_correcao_ainda_nao_commitada_confere_na_arvore_e_o_rev_head_le_o_commit` | árvore suja × commit | passou; vermelho na base |
| árvore limpa = HEAD, sem aviso; trecho só na árvore conta | `ConferirTodas.test_arvore_limpa_nao_avisa_e_trecho_so_na_arvore_conta` | árvore limpa | passou; vermelho na base |
| arquivo ou spec apagados na árvore valem como apagados | `ConferirTodas.test_arquivo_ou_spec_apagados_na_arvore_valem_como_apagados` | vazio (zero specs, rc 2) | passou; vermelho na base |
| caminho com atalho simbólico não se segue | `ConferirTodas.test_link_simbolico_para_fora_nao_se_segue` | alvo fora da árvore | passou; vermelho na base |
| `--base` sem `--rev` acha spec nova não versionada; `--rev` lê o commit | `Conferir.test_spec_nova_ainda_nao_versionada_entra_e_o_rev_explicito_le_o_commit` | spec não rastreada | passou; vermelho na base |
| a árvore só troca a fonte; spec da base fora do diff fica fora | `Conferir.test_spec_da_base_fora_do_diff_fica_fora_tambem_na_arvore` | fora do diff | passou; guarda de regressão (passa na base, esperado) |
| o consumidor `forge-abrir-pr` segue julgando o commit do PR | nenhum | árvore suja no portão | sem teste: A1 |

## Vermelho antes do verde
`bin/forge-testes --vermelho 829e6f418125faf9e86f92a856033165142701ba --modulos test_forge_mutante`, rc 0:
```
vermelho: base=829e6f418125 head=ee59089ec647 módulos=test_forge_mutante (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-arvore.md
contagem: não prova (passa na base)=165; prova (asserção)=5
```
Os 5 que provam são os 5 primeiros testes acima, com `H=ok · B=falha`. Nenhum cai no HEAD.

## Mutantes
`--cobertura --base 829e6f41`: toda condição mudada (linhas 815, 820, 860, 866, 875, 896, 899, 900, 1300) tem mutante declarado (`coberta`); nenhuma `sem mutante`. Rodei `bin/forge-mutante tests/mutantes/v049-mutante-arvore.json tests/mutantes/v049-mutante-arvore-2.json` (carga 2.9, rc 0):
```
AT1 morreu · AT2 morreu · AT3 morreu · AT4 morreu · AT5 morreu · AT6 morreu · AT7 morreu · AT8 morreu · AT9 morreu · AT10 morreu
```
T4 realinhado (`tests/mutantes/v047-specs-conferidas.json`, `--ids T4`): `T4 · morreu · bin/forge-mutante:909`. Zero sobreviventes.

## Cenários e resultado real
- CI do head: check-runs de ee59089e todos concluídos com sucesso (21 verdes, 5 `skipped` de push na develop), fora `bateria`, `bateria (pareceres)` e `catraca`, que esperam o parecer. A suíte completa não foi rodada aqui.
- A1 conferido por leitura: `bin/forge-abrir-pr:58` chama `forge-mutante --conferir --base <mb>` sem `--rev`, e `bin/forge-mutante:1300` faz esse caso ler a árvore; o aviso de árvore suja vai ao stderr, descartado quando rc 0 (`bin/forge-abrir-pr:59-60`). Mesmo achado da segurança (S2, S3). Severidade média: controle do Forge enfraquecido em silêncio, sem caminho remoto.
- A aprovação volta quando o `forge-abrir-pr` fixar o commit e um teste cobrir.
