---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-testes-mapa-leitores
commit: cab1ead923ca0ecbf68ca5882f8f58a3c68a1e6c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (E1.1335, PR 1383, cartão FORGE-TESTES-MAPA-DE-LEITORES-E-NOVOS)

- ci: cab1ead923ca0ecbf68ca5882f8f58a3c68a1e6c verde

## Escopo lido
Diff `6fd94d03..cab1ead9` (merge-base com a develop igual ao Base-sha), dois commits: `bin/forge-testes` (+43), `tests/test_testes_tocados.py` (classe `LeitoresSemLista`), `tests/mutantes/v049-testes-mapa-leitores.json` e `-2.json` (10 mutantes), `tests/mutantes/v047-mapa-testes.json` (o `de`/`para` do mutante da linha `modulos.update` alinhado à linha mudada) e o fragmento `changelog.d/v049-testes-mapa-leitores.md`.

## Checklist
1. Faz o que o cartão pede: `leem_o_caminho` soma ao plano dirigido (`planejar`) e ao afetado (`planejar_afetados`) os testes que leem um arquivo de `agents/` ou `skills/`, sem lista à mão. A metade do `scripts/promover-homolog.py` já valia na develop e ganhou teste que a trava; o PR o declara.
2. Arquitetura e regras: nada de projeto (`R-NEUTRO`); sem custo (`R-CUSTO`); fragmento do changelog no lugar certo; `LEITORES_DE_TEXTO` e `LIMITE_LOCAL` intactos.
3. Legível: duas funções pequenas, docstrings que dizem a regra (string com barra, operando de `/`, argumento de `joinpath`), o filtro barato pelo nome antes do `ast`. Falha fechada coerente com o resto do arquivo: texto que o `ast` não lê entra no plano.
4. Erros: `pedacos_dos_literais` captura só o que o `ast.parse` levanta; `None` distinto do vazio, e o mutante da linha `return None` prova a diferença.
7. Testes: fixture cobre `/`, `joinpath`, `ler("...")`, o nome sem o caminho, o nome partido de propósito (`"agents/" + "qa.md"`, o caso que reprovou o CI do primeiro commit), o texto quebrado com e sem o nome e o caminho fora das duas pastas. Rodei `python3 -m unittest tests.test_testes_tocados.LeitoresSemLista`: 3 testes, OK.
   Guardas do diff: as 8 linhas de guarda novas (`if not LIDO_POR_PARTES`, `if nome not in texto`, `if pedacos is None or`, `return None`, os dois ramos do `ast.walk`, o filtro `isinstance(..., str)` e o `"/" in ... or id(...)`) e as duas chamadas novas nos planos têm um mutante cada, nas duas specs (8 + 2); o PR relata os 10 mortos no head, e o CI do head está verde com `ConferirTodas`.
9. Commits: Conventional Commits em português, um por mudança coerente (a regra e a sua correção pelo CI).
11. Teste de ausência: `test_quem_nao_le_o_caminho...` compara igualdade exata com o conjunto esperado, não só ausência; o teste do promover-homolog afirma os 4 leitores.
12. Sem falso de `git` ou `gh`.
13. Sem flag.

Tamanho (H1): 42 linhas de código em `bin/forge-testes`, um comportamento só.

## Parecer
Aprovado. A regra nova é conservadora (leitor a mais roda teste a mais, nunca a menos), espelha as formas que a `MapaCobreOQueOsTestesLeem` reconhece e tem critério de medida e de reversão no PR. As formas não reconhecidas (`Path("agents", "x.md")`, `os.path.join`) estão declaradas como risco e também ficam fora da checagem que o item alimenta, então não abrem buraco novo. CI do head `cab1ead9` verde em todos os checks concluídos, fora `bateria (espera parecer)`, que aguarda este parecer.
