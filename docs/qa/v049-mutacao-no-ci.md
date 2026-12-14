---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: eab99886961850cabf050745037d7545b35a0be8
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049-mutacao-no-ci (PR 1447, revalidação E1.2172, volta 4)

Revalidação só do delta e8bff49d..eab99886 no domínio do QA: `tests/test_suite_partes.py` (o resto são pareceres em `docs/`). `partir_o_ci` deixa de descartar em silêncio o bloco cujo id o `re.match` não lê: entra como `<sem id N>` e a F6 o vê (falha fechado); S10 (chave complexa `? mutacao2`) e S11 (aspas com escape `"mut\x61cao2"`) no subTest. Responde ao A4 da segurança (volta 4).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A4: id de job que a regex não lê não esconde o job de mutação | test_f6_sondas_s2_e_s3_do_1447_o_mutante_fora_do_job_mutacao_reprova (S10, S11) | chave complexa, aspas com escape; o segundo nome tem de começar por `<sem id` | passou |
| `partir_o_ci` continua lendo o ci.yml real (o bloco vazio do começo não vira sentinela) | `tests.test_suite_partes.FiacaoDoCI` inteira | 16 ids reais do ci.yml | passou (`Ran 21 tests ... OK`, no head) |

## Vermelho antes do verde
O teste e `partir_o_ci` vivem no mesmo arquivo, então o `--vermelho` não separa os dois. À mão, numa cópia: troquei só `partir_o_ci` pela versão de e8bff49d, mantendo os testes novos: `python3 -m unittest tests.test_suite_partes.FiacaoDoCI` dá `FAILED (errors=2)`, `[S10 chave complexa]` e `[S11 aspas com escape]`, ambos `IndexError: list index out of range` (a base lista só `['mutacao']`). Restaurado (`git checkout`, árvore limpa); com a versão atual: `Ran 21 tests ... OK`.

## Mutação
Sem código de controle no delta (`bin/`, `hooks/`, `.githooks/` e `.github/` intocados desde e8bff49d): nenhuma linha de guarda nova sem mutante. O mutante da mudança (`partir_o_ci` sem o ramo `elif`, a versão de e8bff49d) morreu nas duas sondas, como acima; a spec v046 não mudou no delta.

## CI
`gh pr checks 1447` no head 24e3d8e0 (run 49369066271, `headSha` conferido, conclusão success): tudo pass ou skipping, `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` pass, suíte 1 a 10/10 pass, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por esperarem o parecer e o rótulo. O run do próprio eab99886 foi cancelado pelo envio dos pareceres seguintes; o diff de eab99886 a 24e3d8e0 só toca `docs/devops/`, `docs/reviews/` e `docs/security/` (nenhum código).

- ci: eab99886961850cabf050745037d7545b35a0be8 verde via 5f05d3abc14894bccb593290dd04811f2f6fc0c5
- suíte: eab99886961850cabf050745037d7545b35a0be8 rc=0 módulos=test_suite_partes,test_ci_mutacao_job,test_catraca,test_ci_local,test_forge_pronto,test_selo_e_entrega

`python3 -m unittest tests.test_suite_partes tests.test_ci_mutacao_job` em eab99886: `Ran 73 tests in 27.791s`, `OK`; e, numa cópia limpa em eab99886, `python3 -m unittest tests.test_catraca tests.test_ci_local tests.test_forge_pronto tests.test_selo_e_entrega`: `Ran 889 tests in 680.185s`, `OK`. O `via` acima é o run 49368379309 de 5f05d3ab (success, todos os jobs verdes; diff de eab99886 a 5f05d3ab só em `docs/security/`); a linha de suíte cobre os módulos tocados no `commit:`.

Carga (cgroup, `cpu.stat`, fim da rodada; `cpu.pressure` não existe): nr_periods 258504, nr_throttled 126849, throttled_usec 13243839019, acumulados do cgroup. Os testes locais do delta são curtos e determinísticos.

Contagem: críticos 0, altos 0, médios 0, baixos 0. Veredito: aprovado.
