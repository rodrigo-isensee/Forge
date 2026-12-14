---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-declarado-selado
commit: b62db5365e795f9f2b841cd50e37e3c9ee4ca167
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 (E1.1773, PR 1430, PR-1 do ENTREGA-SEM-DECLARADO-VIRA-CONFIRA, X1 e X5)

- ci: b62db5365e795f9f2b841cd50e37e3c9ee4ca167 verde

## Escopo
Head `b62db536` (`gh pr view 1430 --json headRefOid` conferido; depois dele só commits de parecer). Diff da entrega contra a develop: `bin/forge-check` (`declarado_da_forma_antiga`, `declarado_da_entrega`, filtro `mesma_base` em `escopo_das_voltas`), `bin/forge-testes` (módulo novo no `FORGE_CHECK`), `tests/test_entrega_declarado_selado.py`, `tests/test_selo_e_entrega.py` (volta do `JanelaDaEntrega` em `docs/notas/`), specs de mutantes. A volta 1 (`f28b80e5`) fecha o A1 e o A2 do review; o merge `ed55e2d7` manteve os dois módulos em `bin/forge-testes`; `b62db536` ajusta a âncora do M3 do `v0457-escopo-ponto`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| X1: arquivo fora do declarado reprova sem `--brief` (etapa codigo) | `test_x1_arquivo_fora_do_declarado_reprova_sem_brief`, `test_x1_controle_so_o_declarado_passa_ok` | só declarado (rc 0) x fora (rc 1) | passou |
| X1: a volta herda o declarado dos briefs anteriores | `test_x1_volta_herda...`, `test_volta_herda_arquivo_que_so_o_brief_anterior_declara` | brief anterior unido | passou |
| X5: brief achado com Base-sha ou Base diferente não declara | `test_x5_brief_com_outro_base_sha_nao_declara`, `test_x5_brief_com_outra_base_e_o_mesmo_base_sha_nao_declara` | as duas metades da tupla | passou |
| X5 (volta 1): anterior de outro Base-sha ou Base não une | `test_x5_anterior_com_outro_base_sha_nao_entra_na_uniao` (sonda S1), `test_x5_anterior_com_outra_base_nao_entra_na_uniao` | as duas metades na união | passou |
| Selo: brief editado ou de outra etapa não declara | `test_brief_editado_depois_do_selo_nao_declara`, `test_brief_de_outra_etapa_nao_declara` | sha256, etapa | passou |
| Fica como hoje: portão, `--brief`, sem brief selado | `test_etapa_de_portao_segue_confira`, `test_forma_com_brief_fica_como_hoje`, `test_sem_brief_selado_fica_como_hoje` | gatilho só `codigo` sem `--brief` | passou |
| Pedido ilegível: rc 2 sem traceback | `test_pedido_ilegivel_sai_rc_2` | arquivo ausente | passou |
| Forma `--pedido` inalterada | `tests.test_selo_e_entrega.VoltaNaMesmaBranch`, `JanelaDaEntrega` | `mesma_base=None` | passou |

## Verificação
- ci: o run 49084058327 do sha `b62db536` (conferido por `gh run view`: headSha igual, `success`): suíte 10/10, instalação, passos, verificações longas, teto de pulados, catraca (conferência) e árvore já provada em `pass`; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, por desenho. Suíte inteira não rodada à mão.
- Afetados, à mão: `python3 -m unittest tests.test_entrega_declarado_selado` `Ran 14 tests ... OK`; `tests.test_selo_e_entrega.JanelaDaEntrega tests.test_selo_e_entrega.VoltaNaMesmaBranch` `Ran 11 tests ... OK`.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_entrega_declarado_selado` abriu com `vermelho: base=45d1c8efaa78 head=b62db5365e79`; revertidos à base `bin/forge-check` e `bin/forge-testes`; `contagem: não prova (passa na base)=4; prova (asserção)=10`. Os 4 que passam na base são os de "fica como hoje" (portão, `--brief`, sem brief, pedido ilegível), guardas de não regressão por desenho; os 10 de X1 e X5 falham na base.
- Mutação (a 1.ª tentativa foi recusada por carga, repetida sem contornar): `bin/forge-mutante tests/mutantes/v049-entrega-declarado-1.json tests/mutantes/v049-entrega-declarado-1-2.json tests/mutantes/v0457-escopo-ponto.json --base origin/develop`: ED1, ED1b, ED2 a ED11 `morreu`; M1 a M8 do `v0457-escopo-ponto` `morreu` (M3 com a âncora nova). Nenhum sobrevivente. `--cobertura --base origin/develop`: condições mudadas em `:4184`, `:4201`, `:4203` e `:12188` cobertas; a `spec editada` do `v0457-escopo-ponto` é a âncora do M3, conferida.
- Janela de carga (cgroup sem `cpu.pressure`; `cpu.stat`): início `usage_usec 130720298056 throttled_usec 10878164018 nr_throttled 204573`; fim `usage_usec 131332861494 throttled_usec 10881374328`. O semáforo da máquina recusou a 1.ª rodada (load1/nproc 1.00) e liberou depois (0.00).
- Acessibilidade e E2E de navegador: não se aplicam (CLI).
