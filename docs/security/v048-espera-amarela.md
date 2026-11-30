---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: aab24476de613c249982fb2522b02d38b628890f
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1041, desenho da espera amarela, E14.651)

Parecer de desenho, só leitura. A ordem do dono (29/11 21:05) diz que a espera de parecer ou de rótulo fica em andamento, nunca verde nem vermelha. O head põe `statuses: write` no `ci.yml` e no `catraca.yml`. As guardas `tests/test_ci_nao_cancela_parecer.py:50` e `tests/test_falhas_no_resumo.py:240` reprovam o `ci.yml` (CI do head: partes 3/5 e 5/5 vermelhas).

## Gatilhos
Gatilhos: permissões de workflow do CI, token de escrita, portão de merge (checks exigidos `bateria` e `catraca`).

## Achados
- A1 (bloqueante) .github/workflows/ci.yml:755 · statuses: write no ci.yml, que roda o código do PR: quebra as guardas sem escrita (test_ci_nao_cancela_parecer.py:50, test_falhas_no_resumo.py:240). Correção: tirar o job do ci.yml para um workflow próprio, com teste de fixação (opção B abaixo)
- A2 (recomendado) .github/workflows/catraca.yml:94 · statuses: write ao lado da conferência, que faz checkout do PR, sem teste que limite a escrita do catraca.yml. Mover para o mesmo workflow próprio de A1 e estender a guarda sem escrita ao catraca.yml
- A3 (recomendado) .github/workflows/ci.yml:753 · sem guarda de fork: em PR de fork o token é só leitura, o POST do status dá 403 e a espera vira vermelho, contra a ordem do dono. Exigir que o repositório do head seja o próprio, como em obsoletas.yml

## Sondas

## Detalhe dos achados

### Por que statuses: write pesa aqui
Um status gravado com o `GITHUB_TOKEN` sai com o autor `github-actions[bot]`. Prova: `gh api repos/.../commits/aab24476.../statuses` devolve `catraca (espera rótulo) pending github-actions[bot]`. O ruleset fixa a fonte dos checks exigidos em GitHub Actions (`docs/protecao-de-branch.md:22`). Essa fixação barra o token de outra pessoa, mas não o token do próprio Actions. Por isso, um job com `statuses: write` que grave o contexto `bateria` ou `catraca` com `success` satisfaz o portão de merge. As duas guardas sem escrita funcionam como armadilha: qualquer escrita que apareça no workflow que roda a suíte deixa um teste vermelho. Tirar as duas asserções (a proposta recusada) remove essa armadilha do `ci.yml` inteiro. Isso afrouxa controle e cabe só ao dono (`R-CONFORMIDADE`, `R-DECISAO`).

Não sondei a forja (postura passiva). A conclusão sobre a fonte vem do autor do status medido acima e do aviso que o próprio `docs/protecao-de-branch.md:22` já registra.

### (a) Há desenho sem nenhuma permissão de escrita?
Não encontrei um que entregue "em andamento" sem custo nem vermelho. Cada candidato e o motivo:
- **O próprio agregador ficar em andamento.** Um job só fica amarelo enquanto roda. Segurá-lo prende um runner até o teto (360 min) e depois ele sai vermelho, o que fere a ordem. Não serve.
- **Check sem escrita.** Criar ou mudar um check run pede `checks: write`, que também é escrita. Um job do Actions só termina como success, failure, cancelled ou skipped. Skipped é cinza, não em andamento, e um job pulado com o nome exigido passa no ruleset (`ci.yml:725-726`). Não serve.
- **Ambiente com revisor obrigatório** (o job fica "Waiting", amarelo, sem runner nem token de escrita). O repositório é público, então não custa. Mas pede que o dono crie o ambiente nas configurações. Além disso, uma aprovação manual passaria a parecer portão, e a execução esquecida vence em 30 dias e fica vermelha. Não recomendo. Se o dono quiser essa linha, a decisão é dele.

### (b) Workflow próprio com statuses: write: preserva ou contorna?
Preserva o objetivo dos dois testes, desde que venha com teste de fixação. Sem ele, só contorna. O objetivo dos testes é que o workflow que roda a suíte, e com ela o código do PR, não tenha token de escrita, e que qualquer escrita nele fique vermelha. Não é "o repositório não tem escrita em lugar nenhum". O precedente é o `obsoletas.yml:6`, que tirou o `actions: write` do `ci.yml` pelo mesmo motivo. Ele é fixado por `test_ci_nao_cancela_parecer.py:51`, assim como o `diario.yml` (`test_suite_partes.py:761`) e o `release.yml` (`test_forge.py:1759`).

Uma ressalva honesta: o token vale por job, então mudar de arquivo não muda o risco do token em si. O ganho real está na armadilha preservada e no teste que fixa o que o job novo pode gravar. As linhas 50 e 240 ficam intactas. O que o teste novo precisa fixar, por inteiro:
1. exatamente uma permissão de escrita no arquivo novo, `statuses: write`, só no job, com o nível do workflow em `contents: read` ou `{}`;
2. nenhum `actions/checkout`, nenhum artefato baixado, nenhum outro `uses:`;
3. nenhum `${{` dentro do `run:` (entrada só por env);
4. o contexto gravado é só um destes dois literais, `bateria (espera parecer)` ou `catraca (espera rótulo)`, e nunca `bateria` nem `catraca` exatos;
5. o estado gravado é só `pending` ou `success`;
6. o sha alvo é só o head do evento;
7. guarda de repositório: head do próprio repositório (resolve A3);
8. sem `continue-on-error` e com `timeout-minutes`;
9. `ci.yml` e `catraca.yml` sem `write`: as linhas 50 e 240 seguem, e a mesma asserção é estendida ao `catraca.yml` (resolve A2).

Como o arquivo novo é disparado muda a força da solução:
- **B1, `workflow_run` dos workflows CI e Catraca (concluídos):** lê pela API, com `actions: read`, os nomes dos jobs da execução que disparou. Achou o agregador renomeado, grava `pending`; sem espera e com `pending` antigo, grava `success`. Roda sempre a versão da branch padrão: um PR não altera o job que tem o token, e o pior que um PR consegue, renomeando o próprio agregador, é amarelar ou esverdear um contexto que não é exigido. Não há polling. Limite: o GitHub só dispara `workflow_run` pelo arquivo da branch padrão (`main`), então o efeito só aparece depois do merge `homolog` → `main`, que é do dono.
- **B2, `pull_request` (como obsoletas.yml):** vale já na `develop`. Como não herda o `needs` do CI, precisa esperar o agregador do head pela API (`checks: read`), por polling com teto. Estourar o teto deixa o job vermelho, e o token de escrita fica vivo durante a espera. Um PR pode editar o próprio arquivo, o mesmo risco de hoje para qualquer workflow: só o teste de fixação e o review barram.

### (c) Recomendação
Recomendo a **B1** (`workflow_run`, um arquivo só para as duas esperas, com o teste de fixação dos 9 itens). Se o efeito precisar aparecer antes de a versão chegar à `main`, a **B2** com os mesmos 9 itens também é aceitável. Nenhuma das duas afrouxa controle: o `ci.yml` segue sem escrita, as linhas 50 e 240 não mudam e a escrita nova fica presa por teste. O time segue sem esperar o dono. Tirar as asserções afrouxa e fica para o dono. O ambiente com revisor também é decisão dele, porque mexe nas configurações. Donos: `devops-engineer` escreve o workflow, o dono do PR o envia (o token do bot não tem o escopo `workflow`) e o `qa-engineer` escreve o teste de fixação.

Fora do meu domínio, para o `tech-lead`: no head, o check run `catraca (espera rótulo)` segue verde na lista, ao lado do status amarelo de mesmo nome. Vale conferir se isso atende o "nunca verde" da ordem.

Esforço: M (workflow novo, teste de fixação, remoção dos dois jobs).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei leitura do diff, `gh pr checks 1041` e `gh api` de leitura dos statuses do head. Não usei `zizmor` nem `actionlint`, e não instalei nada.
- ci: aab24476de613c249982fb2522b02d38b628890f vermelho (suíte partes 3/5 e 5/5, as guardas de A1)
