---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-prepush-falha-fechada
commit: d6794da161b4f127ab70e5539c6e26490e88433a
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-11-29
---
# Parecer de devops: v048 (E14.656, PREPUSH-MODELO-FALHA-ABERTA, PR #1039)

- ci: d6794da161b4f127ab70e5539c6e26490e88433a verde

## Resumo
Delta de 89c8f592 até d6794da1: proposta de patch em `docs/devops/prepush-falha-fechada.md` (o gancho do modelo não muda neste PR), teste `ModeloFalhaFechada` em `tests/test_pre_push_trava.py`, duas linhas no `MAPA` de `bin/forge-testes` e o fragmento de changelog. Nada em `.github/`, `Dockerfile*`, `compose*` ou IaC.

## Conferência
- Defeito real: `templates/projeto/.githooks/pre-push:274` ainda tem `$(dirname "$0")`; sem `dirname` o `-x` falha e o envio passa sem o `pre-push.local` (falha aberta).
- Conserto proposto: `case "$0" in */*) hook_dir="${0%/*}" ;; *) hook_dir="." ;; esac`, só expansão do bash, sem utilitário e sem depender do PATH. `$0` em `/pre-push` dá pasta vazia e `/pre-push.local`, o caminho certo; sem barra, `.`.
- Teste: `dirname` falso (127) na frente do PATH e um `pre-push.local` que sai 1; exige envio rc 1 com o local rodado. Dois mutantes (volta ao `dirname`; pasta vazia) fazem a falha aberta voltar. Rodei `python3 -m unittest tests.test_pre_push_trava.ModeloFalhaFechada`: 2 testes, OK (ordem do dono: só o arquivo mudado).
- Mapa de `bin/forge-testes`: o gancho do modelo e a proposta disparam `test_pre_push_trava`; coerente com o que o teste lê.
- Achados bloqueantes do parecer anterior: não há parecer de devops anterior deste pedido na branch nem no histórico (nenhum rastro de `docs/devops/v048-prepush-falha-fechada.md`); nada a conferir.
- R-CUSTO, R-MAIN, R-VERIFY: sem workflow novo, sem custo, sem `--no-verify`, sem teste pulado.
- CI: o run do Revisar-sha d6794da1 (CI, Catraca, Obsoletas) concluiu em sucesso; o run do descendente 2e76e953 (só docs/qa e docs/security) também; no head atual (4a6afcae) o CI repete e ainda rodava no momento do parecer.
