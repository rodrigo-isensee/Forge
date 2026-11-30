---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-develop-parte1-timeout
commit: 79fb653bee3a8ced23dd23680ffe4debc5af4b7a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.784, PR 1065, conserto do timeout da parte 1/5 da develop)

Classe T. Review independente do autor, num clone próprio em `~/.forge-contrib/wt/rev-tl500-1065`, no head 79fb653b (base 0db2ec58). Diff: `tests/test_testes_tocados.py` (+5), `tests/pesos-d4.json` (pesos regerados), fragmento `changelog.d/v048-develop-parte1-timeout.md`.

## Achados
- A1 (recomendado) bin/forge-testes:546 · `textos_dos_testes` relê tests/ a cada chamada, e um plano chama-o mais de uma vez (`modulos_do_teste`, `fecho_de_importacao`); o cache ficou só no teste. Guardar a leitura por plano na ferramenta deixa o pre-push mais barato também.

## Parecer
Aprovado.

- ci: 79fb653bee3a8ced23dd23680ffe4debc5af4b7a verde

O CI do head (run 46502256789, `pull_request`, success) tem as 5 partes verdes: 6m55s, 7m55s, 9m25s, 6m11s, 5m28s, todas abaixo do teto de 15 min; só `bateria (espera parecer)` esperava este parecer.

- Cache na `MapaCobreImportacaoEVarredura` (tests/test_testes_tocados.py:896-899): o `lru_cache` envolve `textos_dos_testes` e `importados` só na cópia do módulo carregada pelo `carregar()` da classe (módulo novo por `exec_module`; as outras classes não o veem). As duas funções são puras da árvore, que a classe só lê (nenhuma escrita em RAIZ entre as linhas 889 e 982), e nenhum chamador muda o dicionário ou o conjunto devolvidos. O que o teste prova não muda. Sonda: tirar `*importam` do retorno de `modulos_do_teste` em `bin/forge-testes` com o cache ativo deu `FAILED (failures=154)`; restaurado, `Ran 34 tests ... OK` (a classe mais `test_pesos_teto` e `test_pesos_do_ci`, 80 s).
- Pesos (`tests/pesos-d4.json`): 310 chaves antes, 366 depois, nenhuma removida; as 366 casam com módulo, classe e teste existentes. Chave de classe ou teste só tira testes para unidade própria pelo prefixo mais longo (`unidade_do_teste` no `scripts/suite-paralela.py`), cada teste numa unidade só, e a `completude_da_divisao` do `scripts/suite-partes.py` reprova parte faltando ou repetida; nada pula nem se perde, e o CI verde confirma a completude.
- Teto: `.github/workflows/ci.yml` sem diff (parte com `timeout-minutes: 15`); `tests/test_pesos_teto.py` sem diff.
- Guardas do diff: nenhuma linha de guarda mudada; sem mutante a declarar. Tamanho: 5 linhas de código de teste e dados regerados, dentro do H1.
- Commits: dois, Conventional Commits em português, um comportamento cada (perf do teste; pesos).
