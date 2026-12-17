---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-ci-bateria-dispatch-sem-parecer
commit: cbb6ddd38650986464f40346f4fa6ee2248e41f8
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-16
---
# Review de devops: v049-ci-bateria-dispatch-sem-parecer

- ci: cbb6ddd38650986464f40346f4fa6ee2248e41f8 verde

## Detalhes
Aprovado (E1.2588, PR 1563, classe C, `.github/workflows/ci.yml`). Instância que não é a autora. Só o que a etapa pede: o agregador fora de `pull_request` se chama `bateria (fora de PR)` sem quebrar quem lê o check.

Expressão do nome (`ci.yml:873`): `A && B || (C) && D || ''` vira `(A&&B) || (C&&D) || ''`. Fora de PR dá o sufixo fixo; em PR cai no ramo antigo (`bateria`, ou o sufixo de espera de parecer). Os testes de `tests/test_ci_workflow.py` avaliam a expressão para os eventos e passam.

Quem lê o check, um a um:
- Rodada de push na `develop`: o agregador tem `if: ... (event != push || ref != develop)` (`ci.yml:~880`), logo fica skipped nessa rodada. Skipped já aparecia com o texto cru da expressão (conferido na API, run da marca 0.48.4), não como `bateria`; nada muda para quem lê, e `forge-fechar` ignora skipped (`bin/forge-fechar:1257`).
- `forge-vigiar-ci`: `ESPERA` é lido por regex do `echo "espera=..."` do `ci.yml` e `espera.yml`; importado, devolve os mesmos dois sufixos de antes e os mesmos `SINAIS`. O vigia julga o rollup do PR, onde o nome segue `bateria`. Check pendente de qualquer nome ainda o segura (inalterado).
- `forge-fechar` (passos 4 e 6 e P6): lê os check-runs do head do PR; a promoção `develop` -> `homolog` tem como head um sha de push na `develop`, onde o agregador é skipped, então não surge `bateria (fora de PR)` cancelado sem substituto (o caso do `PROMOCAO-P6-CANCELADO`). Os exigidos `CI/bateria` e `Catraca/catraca` seguem lidos pelo nome do PR.
- Promoção à `homolog` e `homolog` -> `main`: PR é `pull_request`, o nome é `bateria`; `scripts/promover-homolog.py` já filtra o evento `pull_request`; `scripts/arvore-testada.py` lê o job `bateria` do run de PR. O push na `homolog` e na `main` passa a mostrar `bateria (fora de PR)` ao lado do `bateria` do PR, em vez de dois com o mesmo nome (mais claro; ninguém exige o novo nome; o ruleset segue com `bateria`).
- Gate do commit só de parecer (`ci.yml:524`): lê `bateria` no commit anterior do PR, que é run de PR; inalterado.
- Outros workflows (`pareceres.yml`, `espera.yml`, `catraca.yml`, `release.yml`): nenhum lê o agregador de push.

Permissões, ações fixadas, `concurrency` e `timeout-minutes`: sem mudança. Nenhum passo novo, custo de CI zero (`R-CUSTO`).

Ferramentas: `actionlint` e `zizmor` ausentes nesta estação (não instaladas; `scripts/preparar-estacao.sh`), achado de ambiente, sem efeito no veredito porque o diff é uma expressão de `name:` mais comentário, coberta por teste e pelo CI verde. Rodados à mão no Revisar-sha: `tests.test_forge.AntiDuplicacao`, `tests.test_ci_workflow`, `tests.test_espera_amarela`, `tests.test_ci_local`, `tests.test_fechar_checks_do_head`, `tests.test_forge_check_pr` (251 testes, OK).

CI (`gh pr checks 1563`, run de `pull_request` no Revisar-sha `success`; no head descendente só com pareceres também): todos verdes, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

## Custo e rollback
Sem minutos novos de CI nem recurso pago. Volta: reverter a linha `name:` do `agregador` (e o teste e a spec de mutação que a acompanham) para o texto anterior.
