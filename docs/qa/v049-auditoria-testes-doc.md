---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-doc
commit: 69edc0fa00bac7d20eac0938fe4cd00cad6f6809
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 auditoria-testes-doc (PR 1415, rodada 2, E1.1619)

Classe T (só documento e fragmento). Revalida o delta `a5e46a5c..69edc0fa` (E1.1640), que responde aos A1 e A2 do parecer 37353ea7. O restante do parecer anterior segue valendo. Sem teste nem código no delta: vermelho antes do verde e mutação não se aplicam.

## CI
- ci: 69edc0fa00bac7d20eac0938fe4cd00cad6f6809 verde

Check-runs do 69edc0fa: tudo `success` ou `skipped` (jobs só de push na develop), fora `bateria` e `bateria (pareceres)`, que esperam este parecer; `teto de pulados (python 3.12)` concluído `success`; `catraca` verde.

## O delta
`forge-check parecer delta docs/qa/v049-auditoria-testes-doc.md`: o domínio de código e testes não mudou (a5e46a5c..616340ed). `git diff --name-only origin/develop...HEAD`: o fragmento, o relatório e os pareceres; nada em `tests/`. `forge-check docs --base develop`: `docs: ok`. No relatório mudaram: frontmatter da ADR 0004, o item de runs (seção 2), o item de peso (seção 2) e a linha T-9 da seção 4.

## Critério → teste → resultado
| Obrigação | Prova | Fronteira protegida | Resultado |
|---|---|---|---|
| `test_regra_so_na_fonte` passa | `python3 -m unittest tests.test_forge.AntiDuplicacao tests.test_forge.Neutralidade` no head: `Ran 5 tests in 24.568s`, `OK` | cópia de texto de regra fora da fonte | passou |
| Nenhum teste tirado nem mudado | `git diff --name-only origin/develop...HEAD` sem `tests/` | n/a | passou |
| A1: peso da suíte com fonte | `tests/pesos-d4.json` em 0ee707eee: 309 entradas, 5.348,9 s; filtro módulo com `tests/<chave>.py`: 258 módulos, 3.990,6 s; 51 chaves de classe, 1.358,3 s. O relatório diz 261 módulos, 4.022 s, 48 chaves, 1.327 s: o filtro é dito e os totais batem em 309 e 5.349; a divisão difere em 3 entradas (31 s, 0,8%), conclusão intacta | n/a | respondido (resíduo em A1) |
| A2: runs com fonte | `gh api .../ci.yml/runs?created=2026-10-28..2026-11-27`: `total_count` 2.500; `status=success` 1.119. O relatório cita exatamente 2.500 e 1.119 e assume que a contagem original (2.770) não se reproduz | n/a | respondido |
| Frontmatter ADR 0004 | cabeçalho do relatório com `tipo: qa`, `contrato: 1`, `pedido`, `branch`, `commit`, `parecer`, `escopo`, contadores, `data`; `docs: ok` | n/a | passou |
| T-9 corrigida | a linha agora diz que tirar os 3 módulos do CI perde o piso por família das fixtures (`pasta-*` 50, `texto-*` 30 etc.), pois as fatias de `test_hooks` só têm o piso geral; vira "só com decisão do dono" | remoção vai ao dono | passou |

Medidas de 12/12 (1.119 verdes, 711 vermelhos, 1.130 cancelados) conferem na contagem de verdes e no total; vermelhos e cancelados não refeitos (`não medido`).

## Achados
- A1 (recomendado) docs/qa/auditoria-testes-2611.md:36 · Filtro dos módulos dá 258 módulos e 3.990,6 s (51 chaves de classe, 1.358 s), não 261 e 4.022 s; ajustar os 3 números ou dizer o critério exato do filtro. Não muda nenhuma recomendação.
