---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-diario-sobreviventes-3
commit: e89b93f5ece0faedcd39bdfa2a39e1a52ef43875
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2208, PR 1492, CI diário corte 3: testes novos matam três sobreviventes do forge-check)

- ci: e89b93f5ece0faedcd39bdfa2a39e1a52ef43875 verde

## Escopo lido
Diff `1ebf03c2..e89b93f5` (Base-sha do brief), um commit (E1.2202). Arquivos: `tests/test_volta_por_delta.py` (+12), `tests/test_meta85_revalida.py` (+5), `tests/test_conferida_por_branch.py` (+7), as specs `tests/mutantes/conferente-c1.json`, `tests/mutantes/v0479-meta85-forge-check-7.json` e `tests/mutantes/v047-conferida-por-branch-2.json` (+1 teste cada no campo `testes`) e o fragmento `changelog.d/v049-diario-sobreviventes-3.md`. Nenhum arquivo de produção mudou; `bin/forge-check` intocado.

## Os três mutantes contra os testes, um a um
O `bin/forge-mutante` recusou por carga da máquina (load1/nproc 1.00 no teto 0.75), então apliquei à mão a troca literal (`de`/`para`) de cada spec no `bin/forge-check` da minha cópia e rodei cada teste declarado sozinho, com o ambiente limpo; o arquivo voltou ao original depois de cada rodada. Sem mutação, os quatro testes tocados passam no head (4 testes, OK).
- `bin/forge-check:4350`, o filtro por conteúdo da base só nas etapas de merge (troca por `False`), de `conferente-c1.json`: o teste antigo sobrevive; o novo `test_arquivo_que_a_base_ja_tem_igual_sai_so_nas_etapas_de_merge` morre.
- `bin/forge-check:1835`, a branch de trabalho achada pelo sha do head em `base_sem_flag_do_pr` (sem o `branch_do_sha`), de `v0479-meta85-forge-check-7.json`: o antigo sobrevive; o novo `test_base_sem_flag_com_a_ref_em_sha_acha_a_branch_pelo_head` morre.
- `bin/forge-check:3185`, o `base_ref` passado a `desde_e_a_base`, de `v047-conferida-por-branch-2.json`: o antigo sobrevive; o novo `test_forma_antiga_aceita_o_base_sha_como_desde_com_a_conferida_de_a_na_base` morre.

Isso confirma a premissa do PR: os testes declarados antes não distinguiam as três trocas. O CI também roda as três specs inteiras no job "mutação (specs do diff)", verde. A spec `heredoc-donos.json` sem mudança está certa: o controle dela aponta `Hooks.test_fixtures_fatia_1` a `_4`, que existem em `tests/test_hooks.py:772-781`.

## Checklist
1. Faz o que a E1.2202 pede: três sobreviventes morrem com teste de comportamento, sem equivalente declarado e sem tocar a produção.
2. Regras: `R-QA` (teste do ramo, nada de leitura da fonte), `R-CUSTO` (nada pago), `R-NEUTRO` (nada de projeto); fragmento do changelog no lugar, `CHANGELOG.md` intocado.
3. Legível: cada teste traz no comentário a guarda que prova; nomes dizem o comportamento. O de merge cobre as duas etapas de merge por `subTest` e o contraste em `codigo`, o que prova que o filtro é condicional e não sumiço do arquivo.
4. O teste da forma antiga ignora o `rc` com o motivo comentado (só as provas pendentes do fixture) e afirma a linha `base:` positiva e a ausência da recusa de escopo, então não passa vazio.
7. Testes: os três novos passam no head; a suíte inteira, no CI do head.
9. Commit: Conventional Commits em português, um só.
11. Os `assertNotIn` têm contraparte positiva no mesmo teste (`confira "e.txt"` em `codigo`; a linha `base:` na forma antiga). 12. Sem falso de `git` ou `gh`: repositório real do fixture. 13. Sem flag.

Tamanho (H1): 0 linhas de código, só testes, specs e changelog. Guardas do diff: nenhuma (nenhuma linha de produção mudou).

## Parecer
Aprovado. Cada teste novo mata a sua troca, provado pela troca literal da spec contra o teste novo e o antigo em separado; o diff fica nos testes, nas três specs e no fragmento. CI do head `e89b93f5` verde (run 49399071446) em todos os checks concluídos, fora `bateria (espera parecer)`, que aguarda os pareceres.
