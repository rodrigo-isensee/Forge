---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: d0db1568e1c1005457dfa4ff4b5d9846574fd56e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1041, espera amarela, volta 5, E14.677)

Revalidação por delta do parecer anterior (E14.673, commit `0567d10f`, no git). O `forge-check parecer delta` dá o intervalo `0567d10f..d0db1568`. No domínio, só `.github/workflows/espera.yml` (o grupo de concorrência, `:18-21`). Fora do domínio, também li a fixação nova em `tests/test_espera_amarela.py:181-186` e a entrada do mutante em `tests/mutantes/v048-espera-amarela.json`. A pergunta era se o grupo por classe de evento resolve o A1 sem abrir caminho novo. Resolve, e não abre.

Gatilhos: permissões de workflow do CI, token de escrita, portão de merge (checks exigidos `bateria` e `catraca`).

## Achados anteriores
- A1 (recomendado, volta 4): **resolvido** em `espera.yml:21`. O grupo é `espera-<PR>-rotulo` para `labeled`, `unlabeled` e `edited`, e `espera-<PR>-head` para `opened`, `synchronize` e `reopened`. Um rótulo ou uma edição durante o CI não cancela mais a perna CI do run de head. É a correção mínima pedida. Fica presa por `test_7b_o_grupo_de_concorrencia_separa_rotulo_e_edicao_do_head` e pelo mutante que tira o sufixo de classe (`tests/mutantes/v048-espera-amarela.json`, guarda "rótulo e edição não cancelam a espera do CI do mesmo head").

## O delta contra o modelo de ameaças
- **Injeção:** a expressão do grupo usa só `github.event.pull_request.number` e `github.event.action`. Os dois vêm do GitHub, não do autor: o número é inteiro e a ação é um valor fechado entre os 6 tipos do gatilho. O grupo de concorrência não é contexto de shell. Nenhum `${{` entrou no `run:` (`test_3`).
- **Escrita:** nada mudou nas permissões (`:24-25` e `:38-40`), nos dois contextos literais, nos estados `pending` ou `success` nem no `HEAD_SHA` do evento (`:46`, `:87`).
- **Runs em paralelo no mesmo PR:** agora até dois runs (um por classe) podem ter o token vivo ao mesmo tempo. O escopo é o mesmo, já aceito na B2. A perna CI do run de rótulo sai sem gravar (`:59`). As duas pernas Catraca gravam no mesmo contexto. Se o run de head gravar `pending` depois do `success` do run de rótulo, o sinal volta a amarelo. Isso é efeito funcional para o `tech-lead`, e fica do lado seguro da ordem do dono (nunca verde nem vermelho). O `success` segue exigindo o `pending` atual e o job `catraca` em success (`:74-75`).
- **Run de rótulo que fica para trás num envio novo:** ele não é mais cancelado pelo `synchronize` (o grupo é outro), mas grava só no `HEAD_SHA` do próprio evento, o head antigo. Não suja o head novo nem o check exigido.
- **Obsoletas:** `obsoletas.yml:49` cancela só runs do `ci.yml`, então não interfere no grupo novo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Os riscos residuais dos pareceres anteriores seguem como estavam. Usei `forge-check parecer delta`, `git diff 0567d10f d0db1568`, `python3 -m unittest tests.test_espera_amarela` (17 testes OK, com o `test_7b` novo), `gh pr checks 1041` e `gh api` de leitura dos runs do head. `zizmor`, `actionlint` e `gitleaks` não estão no PATH (lacuna); não instalei nada.
- ci: d0db1568e1c1005457dfa4ff4b5d9846574fd56e verde (runs de CI 46342282668, Catraca 46342282697 e Espera 46342282742 do head concluídos em success, todos os jobs em pass; só os status `bateria (espera parecer)` e `catraca (espera rótulo)` seguem pending, o amarelo esperado até o parecer e o rótulo; o `bateria (espera parecer)` gravado às 02:57 UTC pela perna CI do run de head confirma o efeito do grupo novo)
