---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: 0567d10f30a5618e521bff5e313b927ad75f13b8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1041, espera amarela, volta 4, E14.673)

Revalidação por delta do parecer anterior (E14.666, commit `c1d83214`, no git). O `forge-check parecer delta` dá o intervalo `c1d83214..0567d10f`. De `c1d83214` a `3eba0ce4` só entram pareceres em `docs/`. O código está em `0567d10f`. No domínio, só `.github/workflows/espera.yml`. Fora do domínio, também li `tests/test_espera_amarela.py`, que é a fixação. A pergunta era se os eventos `labeled`, `unlabeled` e `edited` no gatilho e o filtro por `created_at` abrem caminho novo. Não abrem.

Gatilhos: permissões de workflow do CI, token de escrita, portão de merge (checks exigidos `bateria` e `catraca`).

## Achados
- A1 (recomendado) .github/workflows/espera.yml:19 · O grupo `espera-<PR>` com cancel-in-progress agora junta os eventos de head e os de rótulo/edição: um `edited` ou `labeled` durante o CI cancela a perna CI do run de `synchronize`, e a nova sai sem esperar (:57). O amarelo de `bateria (espera parecer)` some naquele head

## Detalhe dos achados

### A1 (recomendado): o cancelamento entre classes de evento apaga o amarelo do CI
- **Evidência:** o grupo de concorrência `espera.yml:18-20` usa só o número do PR. A perna CI sai sem esperar nos eventos novos (`:57`). A perna CI do `synchronize` só grava o `pending` quando o agregador `bateria (espera parecer)` do CI termina (`:64-66`). Antes disso ela fica no polling, durante todo o CI.
- **Caminho:** o autor do PR, ou o agente que edita o corpo, ou quem põe ou tira um rótulo, faz isso enquanto o CI do head roda. O run de `synchronize` é cancelado e o novo run não espera o CI. Com isso o status `bateria (espera parecer)` não é gravado naquele head. Não há ganho de ataque: o check exigido `bateria` segue ausente e barrando, e nada fica verde nem vermelho. Por isso a severidade é baixa e o achado é recomendado. O que se perde é o sinal que a ordem do dono de 29/11 21:05 pede.
- **Correção mínima:** separar o grupo por classe de evento, por exemplo `group: espera-${{ github.event.pull_request.number }}-${{ contains(fromJSON('["labeled","unlabeled","edited"]'), github.event.action) && 'evento' || 'head' }}`. O run de rótulo que ficar para trás grava só no `HEAD_SHA` do próprio evento (`:44`), então não suja o head novo. Um teste de fixação deve prender o grupo. Esforço P.
- **Dono:** `devops-engineer` escreve, e o dono envia (workflow). O `tech-lead` confere o efeito funcional.

### O delta contra os 9 itens da fixação
- **Gatilho (item 7):** os tipos novos ficam no `pull_request`, nunca no `pull_request_target`. A guarda `espera.yml:29` vale para todo tipo: em PR de fork, rótulo ou edição pulam o job, e o token nem chega a ser emitido. Teste: `test_7`, com a regex dos 6 tipos.
- **Injeção (item 3):** `ACAO` e `ATUALIZADO` chegam só por `env:` (`:46-47`). O jq lê `env.DESDE` como string e não interpola nada. O `edited` traz título, corpo e base escritos pelo autor, mas o script não lê nenhum deles. Continua sem `${{` dentro do `run:` (`test_3`).
- **Filtro `created_at >= updated_at` (`:60`):** é uma comparação de strings ISO-8601 em UTC. Com `DESDE` vazio, a condição vale sempre, e os eventos de head ficam como antes (último caso do teste novo). Se nenhum run passar no filtro, o laço chega ao teto e não grava nada (`:80-81`), e o amarelo fica. A falha é para o lado seguro do "nunca verde". O `success` continua exigindo `pending` atual mais o job de nome exato `catraca` em success no run (`:72-73`). O filtro só restringe quais runs contam, nunca amplia.
- **Escrita (itens 1, 4, 5, 6):** nada mudou. É `statuses: write` só no job (`:36-38`), com os dois contextos literais, `pending` ou `success`, e o sha do evento. Com mais tipos de evento há mais runs com token vivo, mas o escopo é o mesmo, já aceito na B2.
- **Dependabot:** num rótulo posto por gente num PR do Dependabot, o `github.actor` é a pessoa, então o job roda com o token de escrita. Sem checkout e sem `uses:`, o que roda é o `espera.yml` da ref do PR. Essa é a mesma condição do risco residual "PR que edita o próprio `espera.yml`", já registrado. Não é achado.
- **Achados anteriores:** não havia achado aberto no parecer `c1d83214`. Os riscos residuais dele seguem como estavam.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei `forge-check parecer delta`, `git diff 3eba0ce4 0567d10f`, `python3 -m unittest tests.test_espera_amarela` (16 testes OK, inclusive o novo `test_rotulo_e_edicao_...`, em `tests/test_espera_amarela.py:114-127`), `gh pr checks 1041` e `gh api` de leitura dos runs do head. `zizmor`, `actionlint` e `gitleaks` não estão no PATH (lacuna); não instalei nada.
- ci: 0567d10f30a5618e521bff5e313b927ad75f13b8 verde (todos os jobs dos runs de CI, Catraca e Espera do head em pass; só os dois status de espera seguem pending, o amarelo esperado até o parecer e o rótulo; por isso o gh pr checks 1041 sai 8, o A2 do review)
