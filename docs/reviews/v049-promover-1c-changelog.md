---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-promover-1c-changelog
commit: ed10f034614f5a98efb716ffcdf6aa51b0e5e12b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1215, E1.423)

Escopo lido: o diff `086cb87ff...ed10f034` (5 arquivos, 14 linhas de código em `scripts/promover-homolog.py`, dentro do teto H1).

- ci: ed10f034614f5a98efb716ffcdf6aa51b0e5e12b verde
- detalhe: `gh pr checks 1215` no head, tudo `pass` ou `skipping`, fora `bateria (espera parecer)`, que espera este parecer.
- testes afetados: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_promover_homolog tests.test_fechar` · Ran 184 tests, OK.
- mutantes: não rodados nesta máquina (brief; rodam no CI diário). Conferi `tests/mutantes/v049-fechar-1c-lista-unica.json` à leitura: cada `de` das 8 entradas aparece uma vez só na fonte (contagem por script).

## Achados
- A1 (recomendado) tests/test_promover_homolog.py:740 · "fora de X.Y.Z para antes" (passo 3 do doc) não tem teste próprio; a ordem vem de `tupla()` antes do CHANGELOG e está certa, mas um teste com versão "0.2" e fragmento pendente fixaria que o CHANGELOG não é listado.
- A2 (recomendado) tests/test_promover_homolog.py:701 · três linhas em branco antes de `ConferirVersaoListaUnica` e uma só antes de `ConferirRefSaida` (748); PEP 8 pede duas entre classes.

## Parecer
Aprovado. `conferir_versao` junta entrada ausente, `[Não publicado]` com conteúdo e fragmento pendente numa lista e para uma vez, com `CHANGELOG: N problema(s)` e rc 1. Vale nos dois modos: no `--conferir-ref` (`conferir_ref` conta o parar como 1 falha e segue para a retro e a main) e na promoção (`--dry-run`). `CHANGELOG.md` ausente agora vira `""` e entra na lista sem traceback. Versão menor e fora de X.Y.Z continuam parando antes, porque `tupla()` roda antes da lista.

Os mutantes do PR em `tests/mutantes/v049-fechar-1c-lista-unica.json`: a troca por `problemas[:1]` (scripts/promover-homolog.py:165) é morta por `assert_tres_linhas`, que exige as três linhas e a contagem 3. A troca `if False:` em `if problemas:` (:164) é morta pelo rc 1 dos dois testes b1. Os dois acrescentados além do desenho valem: o da entrada ausente (:155) cobre a guarda que mudou de forma (`if not re.search` sem o `changelog is None or`), e a lista de testes inclui `Versao.test_entrada_da_versao_ausente_no_changelog_para`; o do `or ""` (:154): sem ele `re.search` recebe None e lança TypeError, e `test_sem_changelog_md_lista_a_entrada_e_o_fragmento` afirma rc 1, as 2 linhas e a ausência de `Traceback`. Cada guarda mudada tem um mutante, e o teste é de comportamento (subprocesso no repositório de teste), não de leitura da fonte.

O passo 3 de `docs/promocao-integrador.md` descreve o comportamento novo (as três faltas numa parada só, versão menor ou fora de X.Y.Z antes), e o fragmento `changelog.d/v049-promover-1c-changelog.md` está presente. O commit é um só, em Conventional Commits, com o código, o teste, a spec e o doc juntos.
