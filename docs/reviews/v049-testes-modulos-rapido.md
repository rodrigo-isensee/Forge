---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-testes-modulos-rapido
commit: 71c88ed2b631d061dfc87babe27f0db0d83c87e5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 E1.233 (PR 1188, modulos_do_teste sem varredura quadrática)

Escopo lido: diff `c23c9891..71c88ed2` (bin/forge-testes, 11 linhas de código; teste em tests/test_forge_testes.py; specs tests/mutantes/v049-testes-modulos-rapido-2.json e v048-faixa-forge-testes.json; fragmento em changelog.d/). Teto H1 cumprido.

- ci: 71c88ed2b631d061dfc87babe27f0db0d83c87e5 verde
- runs do head: CI 47320165015 (suíte 1-10/10, bateria, instalação 3.14, teto de pulados, todos success) e Catraca 47320164959 success
- testes do item: `python3 -m unittest tests.test_forge_testes.PlanoSemVarreduraQuadratica tests.test_forge_testes.ModuloDeTesteNoDiff` · Ran 14 tests, OK
- mutantes: `bin/forge-mutante tests/mutantes/v049-testes-modulos-rapido-2.json` · M1-M4 morreu; `bin/forge-mutante tests/mutantes/v048-faixa-forge-testes.json` (M3 com o `de` atualizado) · M1-M8 morreu

Conferência de correção:
- `cita_o_nome` (bin/forge-testes:488): as duas alternativas da regex contêm o nome escapado literal, então `modulo not in texto` só descarta texto que nunca casaria; o plano não muda.
- `varre_a_pasta_de_testes` e `importados` com `lru_cache` (476, 518): funções puras da string do texto, sem estado externo; a chave é o conteúdo, então texto alterado entre chamadas não reaproveita resultado velho. `importados` passa a devolver `frozenset`; o único chamador (543) só usa `in`.
- O teste de equivalência troca as três funções pelo corpo antigo e compara os planos de 6 tocados reais do repositório (todos `dirigido`, com mínimo de módulos afirmado; checklist 11); os testes de custo contam buscas e misses sobre árvore em `$TMPDIR`.
- Guardas do diff (488 e o retorno, 479, o cache em 476) têm um mutante cada, com teste do ramo de falha por comportamento, não por texto da fonte.

## Achados
- A1 (recomendado) bin/forge-testes:541 · fecho_de_importacao ainda relê do disco todo hooks/*.py e tests/*.py a cada tocado e varre `importa` inteiro por nó visitado (550); com muitos tocados o custo de E/S segue linear por tocado. Cartão: ler `lidos` uma vez por raiz, como textos_dos_testes.

## Sondas

## Parecer
Aprovado. Faz o que a E1.226 pede (mesmo plano, sem a regex repetida por texto), com prova de equivalência contra o corpo antigo, teste de custo e um mutante por guarda, todos mortos; CI do head 71c88ed2 todo verde. O A1 é melhoria de desempenho fora do escopo, vira cartão depois do merge.
