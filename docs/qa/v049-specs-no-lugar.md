---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-specs-no-lugar
commit: aae0ce1c9d33cc282992c5f2590a5238cab3f752
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049-specs-no-lugar (E1.1270, PR 1379)

- ci: aae0ce1c9d33cc282992c5f2590a5238cab3f752 verde

`gh pr checks 1379` no head: tudo `pass` (suíte 1 a 10, `catraca`, `catraca (conferência)`, instalação, teto de pulados, árvore já provada), fora `bateria (espera parecer)`, que espera este parecer.

O diff (`cf7fddfe..aae0ce1c`) só toca 8 specs de `tests/mutantes/`, `tests/fixtures/mutantes-pendentes.txt` e um fragmento do changelog. Nenhuma linha de guarda de `bin/`, `hooks/` ou `.githooks/` muda; então não há mutante a declarar para o diff. O teste novo do desenho (`tests/test_specs_no_lugar.py`) não entrou por duplicar a catraca `ConferirTodas` (decisão registrada no corpo do PR); concordo: com a lista vazia ela já reprova a spec desancorada.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| nenhuma spec do repositório com `de` fora do lugar (AR-12) | `python3 -m unittest tests.test_forge_mutante.ConferirTodas` (10 testes, OK) | lista de pendentes vazia | passou |
| nenhuma linha `o trecho aparece N vezes` (antes 9) | `bin/forge-mutante --conferir --todas --rev HEAD`, filtrado por `o trecho aparece`: 0 linhas | `de` com 0, 2, 3 ou 4 ocorrências | passou |
| cada âncora cai na ocorrência que a guarda descreve | leitura de cada `de` contra a fonte; L49 M7 ancora em `relogios_do_cartao` (bin/forge-check:7396), não no cálculo de `leads` (7461) | segunda ocorrência | passou |
| cada mutante reancorado morre | `bin/forge-mutante <spec> --ids ...` | n/a | sem veredito (ver lacuna) |

## Lacuna: mutantes não rodados no sandbox
`bin/forge-mutante tests/mutantes/t1-conf-escopo.json --ids M14` recusou: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado` (defeito conhecido, carga fixa 1.00 no sandbox). Não contornei, nem apliquei o mutante à mão. A prova de que os 9 mutantes morrem no sandbox fica não feita por mim; o corpo do PR afirma 7 mortos à mão, 1 equivalente (`hooks-corpus-rapido` M2) e 1 sobrevivente (`lote-unico-032-l32-2` M15). Script pronto para rodar fora do sandbox: `/root/.forge-contrib/mutante-1379.sh` (um log por spec em `/root/.forge-contrib/mutante-1379-*.log`). Esperado: M14, M5, M49, M7, M2 (pn4), M17 e M20 morrem; M15 sobrevive; M2 (hooks) sobrevive como equivalente declarado.

## M15 sobrevive (teste fraco)
Leitura de `tests/test_suite_paralela.py:772`: o teste afirma `assertIn("test_b.T.test_b[31m", texto)` e `assertNotIn("\x1b", texto)`. O JSON escapa o `\x1b` como `\u001b`, então o `assertNotIn` nunca falha, e o `assertIn` é satisfeito pelo outro campo (`causas`), gravado limpo. O mutante `if True` em `scripts/suite-paralela.py:743` passa por isso. É defeito do teste, anterior ao PR (a spec estava pendente); o PR só põe a âncora no lugar, e o arquivo de teste está fora do escopo. Fica recomendado (cartão SUITE-PARALELA-ID-ESCAPADO), sem bloquear: o PR não muda nem enfraquece a guarda.

## Achados
- A1 (recomendado) tests/test_suite_paralela.py:779 · `assertNotIn("\x1b", texto)` nunca falha (o JSON escapa como `\u001b`) e o `assertIn` casa com `causas`: o mutante M15 de lote-unico-032-l32-2 sobrevive. Cartão SUITE-PARALELA-ID-ESCAPADO.
