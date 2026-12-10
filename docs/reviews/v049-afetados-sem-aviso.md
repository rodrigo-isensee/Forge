---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-afetados-sem-aviso
commit: acba0432828bccf0faf6117d2bf19c56b78f1661
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049, PR 1257 (PREPUSH-AFETADOS-NO-OP-SEM-AVISO)

Etapa E1.569. Lido o diff `d2dd4dd2..acba0432` (`bin/forge-testes`, `tests/test_testes_tocados.py`, `tests/mutantes/v049-afetados-sem-aviso.json`, `changelog.d/v049-afetados-sem-aviso.md`) e o corpo do PR.

## Achados
- A1 (recomendado) bin/forge-testes:657 · com os módulos achados todos "do mapa sem arquivo" (`planejar_afetados`, `:643-646`), o motivo diz "nenhum teste os lê (notas acima)", mas a nota impressa é outra; dizer "nenhum teste rodável os lê" fecha o caso.
- A2 (recomendado) bin/forge-testes:1556 · o título do cartão junta 3 causas (sem `core.hooksPath`, HEAD na base, mapa mudado) e o PR cobre só a 2.ª, com as outras declaradas fora; o cartão não fecha neste merge: as duas restantes viram cartões próprios.

## Sondas

## Parecer
**Aprovado.** Faz o que a parte "HEAD na base" do cartão pede, nem mais: `motivo_sem_teste` (`bin/forge-testes:652-657`) dá o motivo do plano vazio (diff vazio desde o ancestral comum com a base, ou N arquivos que nenhum teste lê) e a linha do `--afetados` (`:1556`) passa a dizer "nenhum teste rodou; <motivo>". O prefixo `forge-testes: nada a rodar`, lido pelo `.githooks/pre-push:590`, não muda, e o ramo sem `--afetados` (`nada alterado; nada a rodar.`, lido por `scripts/conferir-reversao.py:25`) fica igual. Os `de` dos mutantes M17 e M18 de `tests/mutantes/v048-afetados-catraca-custo-3.json` seguem presentes uma vez cada na fonte. A linha de `:1383` (modo `--versoes`) é outro caminho e fica fora.

- Tamanho: 9 linhas de código em `bin/forge-testes` (o resto é teste, spec e changelog), um comportamento só, dentro do H1.
- Guardas do diff: uma só, o `if not caminhos:` (`:655`), com o mutante M1 declarado; ele é morto pelos dois testes (o 1.º recebe "0 arquivo(s)..." em vez de "nenhum arquivo mudou"; o 2.º afirma a ausência de "nenhum arquivo mudou"). A ternária `if args.afetados` não mudou e segue com o M17.
- Teste que cai sem o conserto: a saída antiga não tem "nenhum teste rodou", que os dois testes afirmam; o 1.º confere também o prefixo do hook, saída 0 e nenhum `testes.log`, com e sem `--listar`; o 2.º cobre o diff e os caminhos dados (forma do pre-push).
- Rodados à mão só os 2 testes novos: `Ran 2 tests in 0.406s OK`. Mutação não rodada aqui (é do CI, ordem do brief).
- Fragmento `changelog.d/v049-afetados-sem-aviso.md` presente; corpo do PR com os 6 ataques e o teste de cada um, listados antes do código.
- CI do head: run 47548893678, suíte 10/10, instalação, verificações longas e catraca (conferência) verdes; só `bateria (espera parecer)` pendente, como se espera.

- ci: acba0432828bccf0faf6117d2bf19c56b78f1661 verde
