---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selo-paralelo-sem-quebra
commit: 6e35ef406ef7169e304394faa7556d63490a67fb
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049 selo em paralelo sem quebra (revalidação, E1.2965)

- ci: 6e35ef406ef7169e304394faa7556d63490a67fb verde

Revalidação do parecer anterior (head c158e0f1, aprovado), que ficou desatualizado porque o merge da develop (E1.2963) mexeu em `tests/apoio_volta_unica.py`. Escopo: só o delta do merge 6e35ef40 que cai no domínio do QA, lido com `forge-check parecer delta docs/qa/v049-selo-paralelo-sem-quebra.md --base develop`: `tests/apoio_volta_unica.py` (o teto `interpretador` do corpus dos hooks, 7180061 para 7181720) e `tests/provas/v0479-corpus-custo.md` (as duas seções somadas). Sem mudança de comportamento; o que mais veio no merge é de outros PRs da develop e fica fora.

afrouxamento real: sim. É o da entrega inteira, já declarado nos pareceres anteriores (o selo completa o Fora com etapa nova de outro papel; decisão do dono de 16/12, opção D, rótulo `afrouxa-regra`). O delta deste merge não afrouxa nada: só soma o custo medido do selo ao teto do corpus.

## Critério → teste → resultado (delta)

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teto do corpus dos hooks soma os dois lados do merge (alçada de custo dos hooks até +0,5%) | `tests.test_hooks_volta_corpus` (teto `interpretador` de `MEDIDA_DO_CORPUS`) | 7180061 + 1659 = 7181720 (+31554, +0,441% sobre 7150166, dentro de +0,5%) | passou |
| Lançador dos hooks segue medido pelo mesmo corpus | `tests.test_hooks_volta_lancador` | subprocessos iguais (6816) e 557 execuções | passou |
| Conta da prova bate com o teto | conferência à mão: 7180061 + 1659 = 7181720; 31554 / 7150166 = 0,441% | soma das duas seções de `v0479-corpus-custo.md` | confere |

## Cenários e resultado real

- CI: no `commit:` 6e35ef40, `gh pr checks 1581` mostra tudo verde (29 pass: as 10 partes da suíte do 3.12, `bateria (passos)`, `(pareceres)`, `(python 3.14)`, `(suíte verde, falta parecer)`, `(verificações longas)`, `catraca`, `catraca (conferência)`, as 6 specs de mutação do diff). Único pendente: `bateria (espera parecer)`, que espera os pareceres.
- À mão, os dois módulos que o delta alcança: `python3 -m unittest tests.test_hooks_volta_corpus tests.test_hooks_volta_lancador`, rc=0, `OK` (9 min, no 6e35ef40).
- Vermelho antes do verde e mutantes: não se aplicam ao delta (só teto numérico e prova em documento, sem teste novo nem linha de guarda mudada).

## Riscos e pendências

- O rótulo `afrouxa-regra` é reaplicado depois do último envio dos três pareceres.
