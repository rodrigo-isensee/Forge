---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-cache-modulo
commit: a03a784ed1fad14184a17b6db07f05414e86262a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v049 (E1.1571, PR 1408, PR-A do cache do brief gerar)

- ci: a03a784ed1fad14184a17b6db07f05414e86262a verde

Instância não autora. Diff lido inteiro contra o Base-sha e6738ce2: `bin/forge_check_brief_cache.py` (73 linhas, novo, sem chamador), `tests/test_brief_cache_modulo.py`, `tests/mutantes/v049-brief-cache-modulo.json`, o fragmento em `changelog.d/` e a linha do derivado `docs/indice-forge.md` (E1.1570).

## Achados
- A1 (recomendado) bin/forge_check_brief_cache.py:50 · M6 fora da spec: o `except OSError` é ramo de falha; trocado por `except NotADirectoryError`, o test_raiz_sem_briefs_nao_quebra cai (reproduzido). O teto de 8 manda abrir `v049-brief-cache-modulo-2.json`, não omitir; declarar no PR-B.
- A2 (recomendado) tests/test_brief_cache_modulo.py:1 · nomes fora do §4 do desenho: o teste previsto era tests/test_forge_check_brief_cache.py e a spec tests/mutantes/v049-brief-cache-lote.json; o PR-B deve seguir estes nomes ou o desenho ser atualizado, para não haver duas specs do mesmo módulo.

## Sondas

## Parecer
Aprovado.

- **Escopo (E1.1561, desenho §2 N1 e §4 PR-A):** `Contexto` (`obter`, `descartar`), `chave_do_pedido` (realpath e sha256), `briefs_das_raizes` (um `os.scandir` por raiz, `docs`/`docs/briefs` que é link fora, entrada link ou pasta fora, nome fora de `[A-Za-z0-9._-]` fora) e a conferência de frescor (`linhas_novas`, `conferidas_desde`), que o E1.1561 inclui. Nada de `bin/forge-check` tocado; o N2 (disco) ficou de fora, como decidido, e o docstring diz por quê.
- **T5:** o memo vive na instância; nada em variável de módulo nem `lru_cache` (teste dos dois contextos). **T8:** a chave leva o realpath (teste e M2). **T6/T7:** com o começo do Histórico diferente ou linha nova que confere, recalcula sobre o Histórico inteiro; sem isso, devolve vazio sem chamar o cálculo (testes com contagem de chamadas). `calcular` que levanta não grava no memo.
- **Tamanho (H1):** cerca de 50 linhas de código, um comportamento (o módulo do PR-A); dentro do teto.
- **Commits:** teste antes do código (ec23ecbe, depois 75f61dda), Conventional Commits em português, um propósito por commit.
- **Ferramentas citadas, sem refazer:** CI do head a03a784e verde fora `bateria (espera parecer)` (suíte 10/10, instalação, catraca e conferência, teto de pulados). `bin/forge-mutante` da spec, 1 processo: M1 a M8 morreram; M9 morreu por erro (TypeError de iterar None, o efeito real do operando tirado). `forge-mutante --cobertura --base e6738ce2`: as condições das linhas 24, 44, 49, 59 e 71 cobertas, nenhuma sem mutante. Teste do item: 19 testes OK.
- **Sem bloqueante:** A1 e A2 viram cartão depois do merge (`R-REVIEW`); o A1 tem teste do ramo de falha, só falta o mutante declarado.
