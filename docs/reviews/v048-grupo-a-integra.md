---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-a-integra
commit: 92bbd953c0feaa1e72d894a6895e011d5d5625a7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (PR 1135, E14.1366, revalidação da volta 1)

Escopo (H3): só o delta lido de `forge-check parecer delta docs/reviews/v048-grupo-a-integra.md`, intervalo `21121a6d..92bbd953`, no domínio: `bin/forge-check` (só a docstring de `juncao_de_item_selado`, nenhuma linha de código), `tests/test_selo_e_entrega.py`, `tests/mutantes/v048-grupo-a-integra.json` (GJ-M6 a GJ-M8) e `tests/mutantes/v048-grupo-a-integra-2.json` (GJ-M9, GJ-M10). Os pareceres de QA e segurança no intervalo ficam fora do domínio.

- ci: 92bbd953c0feaa1e72d894a6895e011d5d5625a7 verde

## Parecer
Aprovado. Os três recomendados da 1ª rodada foram fechados:

- A1: `FORA_DO_878 = '...'` voltou ao formato original (tests/test_selo_e_entrega.py:2350).
- A2: `test_conflito_resolvido_a_mao_passa` grava a decisão (conflito em `bin/app`, resolvido e fechado com `git commit --no-edit`, sem recusa), e `test_parecer_posto_na_resolucao_do_conflito_reprova` prova o outro lado (um `docs/reviews/z.md` posto na resolução sai "não conferido"). O teste confere o assunto padrão antes de afirmar, o que impede passar por acaso.
- A3: cada cláusula da guarda tem agora mutante e teste de comportamento do ramo de falha: GJ-M6 (`parecer/`), GJ-M7 (`!= m.group(1)`), GJ-M8 (`len(outros) == 1`, octopus), GJ-M9 (`outros[0] not in shas`, o conferido segue a regra dos blobs). GJ-M10 (`caminho`) está declarado equivalente, e com razão: o único chamador (bin/forge-check:3894) usa `caminho.stem` antes, então o caminho é sempre um `Path` verdadeiro, e a chamada sem caminho vem com `branch=None`, que `m.group(2) == branch` já fecha.
- Docstring: deixou de dizer que o assunto prova a origem. Agora diz que o assunto é texto do autor e que a exceção vale porque o escopo segue inteiro no diff do PR. Isso bate com o código.

Verificadores que rodei (só o que o delta toca): `JuncaoDeItemSelado` (test_selo_e_entrega) e `EntregaConfereOMerge` (test_revisor_wt), 19 testes OK. `bin/forge-mutante tests/mutantes/v048-grupo-a-integra.json`: GJ-M1 a GJ-M8 morreram. `bin/forge-mutante tests/mutantes/v048-grupo-a-integra-2.json`: GJ-M9 morreu e GJ-M10 saiu equivalente. Suíte inteira: o CI está verde no `commit:` (linha acima), e não a rodei de novo.
