---
tipo: revisao-devops
contrato: 1
pedido: v052
branch: melhoria/v052-ci-suite-314-na-develop
commit: 6cf8e88c0d310cd7f321d2687115e7df04826f81
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-31
---
# Review de devops: v052 (suíte no 3.14 a cada PR mesclado na develop, PR 2047)

## Achados
- A1 (recomendado) .github/workflows/diario.yml:25 · a rodada da junção e a do dia passam a ter grupos distintos e podem rodar o aviso ao mesmo tempo; sem issue aberta, as duas podem criar uma. Conserto: `concurrency` próprio no job `cartao`

## Detalhes
Aprovado. Nenhum bloqueante. O recomendado só acontece com as duas rodadas vermelhas quase juntas e sem aviso aberto.

- ci: 6cf8e88c0d310cd7f321d2687115e7df04826f81 verde

afrouxamento real: não. Nenhum check exigido, permissão, teste ou cobertura sai, e o dia segue rodando tudo. A asserção que proibia `pull_request` no `diario.yml` deu lugar à que exige o gatilho exato e proíbe `pull_request_target`; é a mudança de comportamento pedida, com execução a mais. O rótulo vem de o diff tocar arquivo protegido (regra da catraca), não de controle mais fraco.

### Gatilho, fila e cancelamento
- **Junção:** `pull_request` `closed` na `develop` com `merged`. A suíte faz checkout do `merge_commit_sha`.
- **Espera da junção seguinte:** o `forge-fechar` espera runs de `push` e, nos de `pull_request`, filtra `ci.yml` e `catraca.yml`. O run novo não entra em nenhuma das duas. O `obsoletas.yml` cancela só o `ci.yml`.
- **Fila:** um run de junção em curso e um pendente; o mais novo substitui o pendente e o em curso termina. O commit mais novo contém os anteriores. Sobra uma janela estreita: eventos de duas junções quase simultâneas entregues fora de ordem deixariam o commit mais novo para a próxima junção ou para o dia.
- **PR fechado sem merge:** grupo próprio, todos os jobs pulados, zero minuto.
- **Dia:** mesmo `cron` e `workflow_dispatch`, mesmos três jobs, `ref: develop`. A condição do aviso no dia é equivalente à anterior. Muda o nome do grupo (achado acima).

### Custo e tempo
Dinheiro: zero. O repositório é público e o runner é o padrão; não há cache, artefato nem segredo novo (`R-CUSTO`).

Tempo de máquina, medido nas três últimas rodadas do Diário (29 a 31/12): as 5 partes somam de 61 a 65 minutos, e a parte mais longa vai de 14 a 17 minutos. É o acréscimo por junção que roda, fora da espera do merge. Junções que chegam com um run em curso se agrupam. São até 5 jobs ao mesmo tempo, disputando runners com as checagens dos PRs. A parte mais longa medida (1040 s) está perto do `timeout-minutes: 20`, que o diff não muda.

### Envio direto e token do Actions
- **Envio direto à `develop`:** não há PR fechado, a suíte no 3.14 não roda na hora; fica para o dia.
- **Junção feita com o `GITHUB_TOKEN`:** o GitHub não dispara workflow por evento desse token; também fica para o dia. Nenhum workflow atual mescla. Se a junção automática vier a usar esse token, este gatilho deixa de cobri-la.
- **PR de fork mesclado:** a suíte roda com token de leitura; o `cartao` falha ao escrever a issue e o vermelho aparece no run, como o cabeçalho do arquivo diz.

### Segurança do pipeline
`permissions` não mudam (`issues: write` só no `cartao`, sem checkout), `persist-credentials: false` nos checkouts, ações fixadas por SHA. O `merge_commit_sha` entra em `ref:`, não em `run:`. O run de junção executa o código já mesclado.

### Ressalvas sem achado
- O gatilho `closed` nunca executou: os testes avaliam as expressões em Python, não no GitHub. A primeira prova é o run da junção deste PR; vale conferi-lo.
- O vermelho do run de junção fica como check no head do PR já mesclado. A contagem de "PR mesclado com check vermelho" do `forge_governanca.py` passa a poder incluí-lo.

### Conferido
- CI do head: suíte no 3.12 em 10 partes, `bateria (passos)` com `actionlint` e `zizmor` verdes, `shellcheck` e as quatro specs de mutação do diff.
- Na cópia de revisão: `tests.test_ci_suite_314`, os dois testes do diário em `tests.test_suite_partes` alterados pelo diff e `tests.test_diario_mutantes_matriz`: 12 testes, OK.
