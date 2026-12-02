---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-espera-nao-segura-maquina
commit: 41d4c80c10783682ba05373ab1c40914168fdab6
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-02
---
# Review de devops: v048 (PR 1117, Espera não segura máquina, E14.1266)

- ci: 41d4c80c10783682ba05373ab1c40914168fdab6 verde

## Achados
- A1 (recomendado) .github/workflows/espera.yml:1 · actionlint e zizmor ausentes nesta estação (preparar-estacao.sh); a leitura do workflow foi manual e o CI do sha rodou as duas ferramentas (ci.yml:540) verde.

## Detalhes
Aprovado. Revisão independente numa cópia própria, no head remoto da branch; o diff do Revisar-sha até o head toca só docs/qa, docs/reviews e docs/security. Checks do sha 41d4c80 lidos pela API (todos concluídos; os pulados são os jobs de push na develop).

- Gatilho: `workflow_run` dos workflows `CI` e `Catraca` (nomes conferidos em ci.yml:1 e catraca.yml:1), tipo `completed`. O `if` exige `event == pull_request`, repositório de origem igual ao deste e ator diferente de dependabot. Sem checkout e sem código do PR, então o risco clássico do `workflow_run` (executar código de fork com token de escrita) não existe. A supressão do zizmor é por linha, só do gatilho, e justificada no cabeçalho.
- Permissões: `contents: read` no topo; no job `actions: read` e `statuses: write`, só o que usa. Todo dado do evento entra por `env:`, nunca interpolado em `run:`. O nome do fluxo passa por `case` fechado.
- Timeout: `timeout-minutes: 5` (era 45), com o job sem laço nem `sleep`: lê os jobs do run uma vez e grava um status. A falha da API sai vermelha (falha fechada), como antes.
- Contexto exigido: inalterado. Os contextos gravados seguem `bateria (espera parecer)` e `catraca (espera rótulo)`; nunca `bateria` nem `catraca`. O ruleset exige `bateria`, `bateria (python 3.14)` e `catraca`; o job `espera em andamento` não é exigido. Nenhum veredito muda.
- Fila de máquinas (defeito motivador): antes, 1 job por PR e por fluxo (matriz CI e Catraca) ficava preso até 45 minutos em polling. Agora cada run concluído de CI ou Catraca gera 1 job de segundos, sem espera. `concurrency` por sha e fluxo com `cancel-in-progress: false` não cancela gravação em curso. Fila do GitHub na leitura: 0 runs esperando e 0 em andamento.
- Limite documentado: `workflow_run` só lê o arquivo da `main`. Até a release chegar lá o amarelo não aparece e o check exigido segue ausente e barrando, como o cabeçalho registra. Aceito: sem efeito no veredito.
- Mudança de comportamento sem defeito: o amarelo passa a aparecer quando o run inteiro conclui, não quando o job agregador termina. Dentro do propósito (a espera só existe depois do run).
- R-CUSTO: repositório público, minutos de Actions sem custo, e menos minutos que antes. R-MAIN, R-VERIFY: nenhum `continue-on-error`, escrita na `main` ou check desligado.
- Ferramentas: actionlint e zizmor ausentes localmente (A1); o CI do sha rodou ambos verdes.

## Custo e rollback
Custo de dinheiro zero; menos minutos de CI que a versão anterior. Rollback: reverter o commit do `espera.yml` (volta ao gatilho `pull_request` com polling); nada persistente, pois só grava status de commit.
