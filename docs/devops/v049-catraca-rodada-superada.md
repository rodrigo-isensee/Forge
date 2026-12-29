---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-rodada-superada
commit: 8d1d24b0d206fa3b61b3c77f77ed2a2de925a55e
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-27
---
# Review de devops: v049-catraca-rodada-superada

## Parecer
Aprovado. Sem achado. Instância revisora, não a autora. PR 1845, etapa E1.4164.

afrouxamento real: não. A rodada superada só deixa de emitir um `catraca` vermelho quando o head não tem `catraca` ou o último é `failure`, `cancelled`, `timed_out`, `action_required` ou `stale`, e nesses casos o check exigido já não está satisfeito. Ela nunca emite o nome `catraca`. O rótulo `afrouxa-regra` é pedido por a mudança tocar workflow protegido.

- ci: 8d1d24b0d206fa3b61b3c77f77ed2a2de925a55e verde

## Detalhes
CI do head (`gh pr checks 1845`): concluídos e verdes, fora os dois status pendentes de parecer e de rótulo. Os jobs que não se aplicam a PR aparecem como pulados. `actionlint` e `zizmor` passaram no job `bateria (passos)` deste head; os dois faltam na estação. `tests.test_catraca_rodada_superada` e `tests.test_espera_amarela`: 24 testes, OK. A suíte e a mutação são as do CI.

Workflow `.github/workflows/catraca.yml`:
- Permissões: sem mudança. A leitura nova dos check-runs usa o `checks: read` que o job `conferencia` já tinha; o agregador segue com `permissions: {}`.
- Gatilhos e concorrência: sem mudança (`pull_request`, grupo por ref, `cancel-in-progress: false`).
- Entrada não confiável: nenhuma nova em `run:`. O texto gravado em `GITHUB_OUTPUT` é fixo.
- Nome do agregador: a saída `steps.rodada.outputs.superada` vem antes da saída `espera` das regras, e o sufixo só vale com a conferência em `success`. Conferência vermelha continua saindo como `catraca`.
- Falha de leitura, na lista de rodadas ou nos check-runs, sai vermelha. `success`, `skipped`, `neutral`, em andamento e valor não previsto também.
- Espera amarela (`espera.yml`): a rodada superada não tem o job que grava o `pending` nem o `catraca` que o encerra; o status fica como está e a rodada nova decide.
- Consumidores do nome do check (`bin/forge-fechar`, `bin/forge-check`): o nome novo não casa com os padrões de `catraca` em andamento nem de espera de rótulo.

Casos de borda, todos sem abrir a barreira:
- Se a rodada nova se perder (cancelada à mão, por exemplo), o `catraca` fica faltando ou no vermelho anterior. Volta: editar o PR, mexer no rótulo ou reexecutar a rodada inteira.
- Entre a rodada superada e o job da nova, a lista do PR pode não mostrar vermelho. O merge segue barrado pelo check exigido.
- Reexecutar só o agregador de uma rodada superada sai vermelho com o nome com sufixo; não emite `catraca` verde.

Proteção de branch (rulesets lidos em `develop`, `homolog` e `main`): os exigidos seguem `bateria`, `bateria (python 3.14)` e `catraca`. Nada a alterar pelo dono na proteção.

Limite da prova: a única rodada do head (52148175870) passou pelo caminho que não é superado. O caminho superado foi provado só pelos testes com `gh` falso, não no GitHub. A frase do corpo do PR de que o workflow não rodou no GitHub vale para esse caminho.

## Custo e rollback
Custo zero (`R-CUSTO`): repositório público, sem job, runner, cache ou artefato novo; no máximo uma leitura a mais da API por rodada superada.

Volta: reverter por PR os três commits da branch (workflow, teste e spec de mutante juntos). O diff reverso aplica limpo sobre o head (`git apply -R --check`). A volta também toca workflow protegido: pede o rótulo do dono e o envio por quem tem o escopo `workflow`. Gatilho da volta: PR mesclável sem `catraca` verde da rodada mais nova no head.
