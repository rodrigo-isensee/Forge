---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: a8be3edfd58d98d2c70436b8aff456b076b0a958
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049-mutacao-no-ci (PR 1447, revalidação E1.1934)

Revalidação do delta desde 27c9c9ef (`forge-check parecer delta`): ci.yml (só comentário), bin/forge-check (família `(*)` em checks_ruins), spec de mutantes v046 (quatro mutantes novos), test_forge_pronto, test_selo_e_entrega, test_suite_partes. O A1 do parecer anterior (nome da perna da matriz) está resolvido.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nome do check exigido bate com o check vivo (A1) | test_s1_pernas_da_matriz_da_mutacao_do_1447 | perna em pass, ausente, fail, skipping, job vizinho de nome parecido | passou |
| JOBS_DO_AGREGADOR iguala os needs do `bateria`, com a família de matriz | test_os_jobs_do_agregador_sao_os_needs_do_job_bateria_do_ci | job com `matrix:` sem `matrix.` no nome | passou |
| Job do agregador ausente ou pulado reprova (perna) | test_job_do_agregador_ausente_ou_pulado_reprova | bucket None e skipping | passou |
| F6: forge-mutante só no job `mutacao` (id com dígito, topo do ci.yml) | test_f6_sondas_s2_e_s3_do_1447_o_mutante_fora_do_job_mutacao_reprova | job novo com dígito; `defaults:` no topo | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 27c9c9ef --modulos test_forge_pronto,test_suite_partes`: `contagem: não prova (passa na base)=103; prova (asserção)=2`. Os 2 que provam são os testes novos do delta (sonda S1 e a F6 das sondas S2 e S3); os 103 são testes antigos dos módulos, sem relação com o delta.

## Execução
`python3 -m unittest tests.test_forge_pronto tests.test_suite_partes.FiacaoDoCI tests.test_selo_e_entrega`: `Ran 298 tests in 638.608s`, `OK`.

## Mutação
A spec `tests/mutantes/v046-ci-lote-e1.json` declara um mutante por linha de guarda mudada em `checks_ruins` (sufixo `(*)`, corte do sufixo, prefixo com espaço e parêntese, fim do nome): quatro linhas, quatro mutantes. A rodada local de `bin/forge-mutante --base 27c9c9ef` recusou, sem veredito: máquina acima do teto de carga (load1/nproc 1.00 contra 0.75), nada executado. O veredito vem do check do CI no head: `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` pass (run 49180869988), que roda a spec inteira e reprova com sobrevivente.

## CI
`gh pr checks 1447` no head 42430017 (a8be3edf mais o parecer do review, só docs): tudo pass (bateria pareceres, passos, python 3.14, verificações longas; mutação lista e a perna da spec; suíte 1 a 10/10; teto de pulados; instalação; catraca), fora `bateria (espera parecer)`, pendente por esperar este parecer.

- ci: 42430017dee7c86c5cb28af8bb21b91dc7a57fc8 verde

Carga (cgroup, `cpu.stat`, fim da rodada): nr_periods 1081311, nr_throttled 599827, throttled_usec 30268910003, acumulados do cgroup; a suíte local rodou apertada, o que explica a recusa dos mutantes locais.

Contagem: críticos 0, altos 0, médios 0, baixos 0. Veredito: aprovado.
