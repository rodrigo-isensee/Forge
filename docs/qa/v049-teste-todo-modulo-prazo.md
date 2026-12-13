---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-todo-modulo-prazo
commit: 40f42137378a9eab082ab3575849f84f5de0c8da
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 teste-todo-modulo-prazo (PR 1438, E1.1805)

- ci: 40f42137378a9eab082ab3575849f84f5de0c8da verde
- suíte: 40f42137378a9eab082ab3575849f84f5de0c8da rc=0 módulos=test_ambiente_git

Escopo: o diff contra a develop tem 4 arquivos (changelog.d, tests/apoio_carga_dirigida.py, tests/test_ambiente_git.py, tests/mutantes/v049-teste-todo-modulo-prazo.json); sem código de produção. `gh pr view 1438` confirma o head 40f42137, sem commit posterior.

## Achados
- A1 (recomendado) tests/apoio_carga_dirigida.py:14 · o filtro "da biblioteca" usa o prefixo do stdlib; se site-packages ficar sob esse prefixo, módulos de terceiros também são preservados. Inofensivo (não importam tests/), mas a preservação é mais larga que o dito.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Todo módulo de tests/ carrega como `tests.<módulo>`, um a um e do zero | `ModoDirigido.test_todo_modulo_de_tests_carrega_como_tests_modulo` | mínimo de 15 módulos (guarda de suíte vazia) | passou |
| Módulo que não carrega reprova (stderr traz a causa) | `test_modulo_que_nao_carrega_reprova` | ImportError no segundo módulo | passou |
| Módulo que só carrega pelo anterior reprova (caminho e módulos do projeto não vazam), mesmo com nome de biblioteca padrão (`this`) | `test_modulo_que_so_carrega_pelo_anterior_reprova` | `import ajuda` e `from this import` sem caminho | passou |
| Biblioteca padrão preservada entre módulos (prazo 120 s para 13 s) | os 3 testes acima | n/a (tempo) | 3 testes em 12,6 s |

## Cenários e resultado real
- Não confere menos: leitura do helper `tests/apoio_carga_dirigida.py`: o caminho é restaurado a cada módulo, todo módulo novo fora de built-in, frozen e pasta da biblioteca padrão é descartado, e a asserção de que `tests/` não está no caminho continua. O módulo de projeto com nome da biblioteca (`this`) é descartado porque a origem decide, não o nome (TM4).
- Local: `python3 -m unittest -v tests.test_ambiente_git.ModoDirigido`: 3 testes OK em 12,6 s.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_ambiente_git`: `prova (API ausente)=2` (os dois testes novos), `não prova (herdada da base)=20` (os demais, com erro de carga na base pelo import novo do helper, sem teste novo neles).
- Mutação (Controlador, fora do sandbox, log `/tmp/claude-0/forge-mutantes-v049-melhoria-v049-teste-todo-modulo-prazo-tech-lead.log`, head 40f42137): TM1 a TM5 `morreu`, `rc=0`. Conferi a lista contra o diff: as 5 linhas de guarda do helper (importação, descarte, filtro da biblioteca, nome em vez de origem, restauro do caminho) têm um mutante cada.
- Pronto (Controlador, log `/tmp/claude-0/forge-pronto-v049-melhoria-v049-teste-todo-modulo-prazo-tech-lead.log`, 3.14): `rc=0`, afetados, 1000 testes em 31 módulos.
- Sem teste pulado neste pedido; sem banco nem navegador. Janela de carga (cgroup, sem `cpu.pressure`, `cpu.stat`): no fim da rodada `usage_usec=227993615681`, `throttled_usec=20567934685`; o teste passou em 12,6 s, folga de 9x sobre o prazo de 120 s.
- CI do head 40f42137 (`gh pr checks 1438`): bateria (passos, pareceres, verificações longas, python 3.14), suíte 1/10 a 10/10, instalação, teto de pulados, catraca, catraca (conferência), árvore já provada, tudo pass; só `bateria (espera parecer)` pendente, que espera este parecer.
