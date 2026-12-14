---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: e8bff49d47dd85fb8c47b336eb9b43c057c41eb3
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049-mutacao-no-ci (PR 1447, revalidação E1.2164, volta 3)

Revalidação só do delta 26ca0adb..e8bff49d no domínio do QA: `tests/test_suite_partes.py` (o resto do delta são pareceres em `docs/`). `partir_o_ci` passa a partir em toda linha de dois espaços que não seja comentário e a ler o id com aspas opcionais; três sondas novas (S7 a S9) na dimensão da linha do id. Responde ao A4 da segurança (dimensão fechada).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A4: nenhuma forma da linha do id esconde o job de mutação | test_f6_sondas_s2_e_s3_do_1447_o_mutante_fora_do_job_mutacao_reprova (S7 a S9) | estilo de fluxo, espaço antes do `:`, âncora `&m` | passou |
| `partir_o_ci` continua lendo o ci.yml real | `tests.test_suite_partes.FiacaoDoCI` inteira | ids reais do ci.yml | passou (21 testes, OK) |

## Vermelho antes do verde
O teste e a função `partir_o_ci` vivem no mesmo arquivo, então o `--vermelho` não separa os dois. À mão, numa cópia: troquei só `partir_o_ci` pela versão de 26ca0adb, mantendo os testes novos: `FiacaoDoCI` cai com `FAILED (failures=3)`, um por subteste `[S7 fluxo]`, `[S8 espaço antes do :]`, `[S9 âncora]`. Restaurado (`git checkout`, árvore limpa). Com a versão atual: `Ran 21 tests ... OK`.

## Mutação
Sem código de controle no delta (`bin/`, `hooks/`, `.githooks/` e `.github/` intocados desde 26ca0adb): nenhuma linha de guarda nova sem mutante. O mutante do `partir_o_ci` (regex antiga) é o da seção acima e morreu nas três sondas.

## CI
`gh pr checks 1447` no head e8bff49d (run 49351672705, `headSha` conferido): tudo pass (bateria pareceres, passos, python 3.14, verificações longas, suíte 1 a 10/10, teto de pulados, instalação, mutação lista e a perna da spec, catraca conferência, árvore já provada), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por esperarem o parecer e o rótulo.

- ci: e8bff49d47dd85fb8c47b336eb9b43c057c41eb3 verde

Contagem: críticos 0, altos 0, médios 0, baixos 0. Veredito: aprovado.
