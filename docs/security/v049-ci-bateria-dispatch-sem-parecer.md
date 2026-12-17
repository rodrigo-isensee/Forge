---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ci-bateria-dispatch-sem-parecer
commit: cbb6ddd38650986464f40346f4fa6ee2248e41f8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049, PR 1563 (E1.2585, AT1 e AT2 de ataques-mescla-automatica-develop)

Base `bd671ab843c37e6c488045da56bd6206873bc16e`, head `cbb6ddd38650986464f40346f4fa6ee2248e41f8`. Diff lido inteiro: `.github/workflows/ci.yml` (nome do agregador), o fragmento de changelog, a spec `tests/mutantes/v049-ci-bateria-dispatch.json`, o M5 realinhado de `tests/mutantes/v049-espera-amarela.json`, `tests/test_ci_local.py:1218` e a classe `BateriaForaDePrNaoTemONomeExigido` (`tests/test_ci_workflow.py:678-710`). Os ataques citados são os da `docs/security/ataques-mescla-automatica-develop.md` (commit `2c62d5ad`, branch `melhoria/v049-mescla-automatica-develop`).

## Gatilhos
Gatilhos: CI e workflow, controles do Forge (check exigido pelo ruleset, portão dos pareceres)

## Resultado
- **AT1 fecha para todo head que contém o commit `55d2b07f`.** Com o `ci.yml` do PR, a expressão de `ci.yml:873` dá `bateria (fora de PR)` em qualquer evento diferente de `pull_request` (dispatch, push, e os que nem são gatilho), com qualquer resultado dos needs e mesmo com a saída de espera. A precedência do `&&` sobre o `||` foi conferida: em `pull_request` o ramo antigo fica intacto (`bateria`, ou o sufixo de espera). Teste: `tests/test_ci_workflow.py:700` (4 eventos x 4 resultados). Os mutantes da spec nova cobrem a volta do nome exato, o filtro só de push e o sufixo vazio.
- **AT1 não fecha para head sem esse commit.** O `workflow_dispatch` roda o `ci.yml` do ref escolhido. Uma branch que nasce de uma develop anterior à junção, e não traz a develop de volta, roda o arquivo antigo e ganha o nome exato. O servidor aceita isso: "branch atualizada" está desligado (`docs/protecao-de-branch.md:21`). A catraca também não vê nada, porque o merge de teste fica com o `ci.yml` novo da base e o diff dele contra `HEAD^1` não toca `.github/` (`catraca.yml:59`). Nenhuma mudança no `ci.yml` resolve isso, porque o arquivo que roda é o do head, e o head é do atacante. Só o leitor por rodada fecha (RB2 do documento de ataques). Hoje o caso fica latente: na develop só o `bin/forge-fechar` mescla, e o passo 1 dele confere os pareceres no `forge-check pr` local. Está em A1 (texto) e A2 (residual).
- **Nenhum caminho novo.** O nome `bateria (fora de PR)` não é exigido. O `espera.yml` ignora rodada fora de `pull_request` (`espera.yml:38`) e não casa o nome. O `arvore-testada.py --do-pr` continua lendo só o job `bateria` de rodada `pull_request` (`scripts/arvore-testada.py:204`, `:223`). No `forge-fechar`, o nome novo entra em "todo check-run do head verde": vermelho ou pendente para ou espera, e isso é falha fechada, que só trava o próprio PR. O `eval` do teste lê só a linha `name:` do workflow da própria árvore, num ambiente vazio, e no CI, que já roda o código do PR com `contents: read`. Não há escrita nem permissão nova.

## AT2 (avaliado sem custo: leitura estática, sem sonda no GitHub)
- **O caminho.** O agente autor empurra `melhoria/z` com a mudança protegida (por exemplo, um arquivo de `hooks/`, que o token alcança). Abre um 2.º PR da mesma branch com base `z`. A catraca desse PR diffa contra `HEAD^1 = z` (`catraca.yml:59`), não vê nada protegido e cria um `catraca` verde no mesmo sha. Depois o autor fecha o 2.º PR. O check fica no sha.
- **Explorável hoje, pela leitura do `forge-fechar`, e não só na mescla nativa.** `checks_do_head_verdes` lê os check-runs por sha (`bin/forge-fechar:1270`) e julga pelo id mais alto de cada nome (`:1281`), sem olhar o evento, o PR nem a base. A recusa de "mais de um PR aberto" (`:1325`, `:1508`) não vale depois que o 2.º PR é fechado. O PR 1 tem só `catraca (conferência verde, falta rótulo)` e nenhum `catraca` exato. Então o `catraca` verde do PR fechado vence, e a mudança protegida entra sem o rótulo do dono, mesmo com os três pareceres. Severidade: alta (fura a decisão do dono, `R-CONFORMIDADE`). Não foi sondado: a postura proíbe sonda no repositório do Forge, e o repositório descartável fica fora desta etapa.
- **O que fecha.** Fecha no leitor: o `forge-fechar` (e qualquer mesclador) só conta check-run de rodada `pull_request` cujo `pull_requests[]` traz este PR com a base `develop` (RB2). Isso também fecha o resíduo do AT1. Fica fora do diff deste PR e vira cartão, não achado.
- **A proposta de `branches: [develop, homolog, main]` no `pull_request` do `ci.yml` e do `catraca.yml`.** Vale como camada a mais, barata: PR para base `melhoria/*` deixa de rodar e de criar check. Não quebra o check exigido, porque todo PR para as três bases continua rodando. Não fecha sozinha: o arquivo que vale é o do merge de teste, montado do head com a base `z`, e com os dois anteriores ao filtro o filtro não existe. Implementa o `devops-engineer`, e o envio é do dono (o bot não tem o escopo `workflow`).

## Achados
- A1 (recomendado) .github/workflows/ci.yml:874 · O comentário (874-877) e o changelog dizem que o nome exato só sai de rodada de PR. Só vale para head que contém este commit: head de base antiga roda o ci.yml dele (S1). Diga o limite nos dois e cite o RB2 como o fecho do AT1.
- A2 (recomendado) .github/workflows/ci.yml:873 · não explorável: hoje só o forge-fechar mescla na develop, e o passo 1 dele confere os pareceres. Na mescla nativa o RB2 já bloqueia. Resíduo do AT1: head sem este commit dá bateria exato no dispatch (S1, S2). Fecha no leitor por rodada (RB2), não no ci.yml.

## Sondas

## Detalhe dos achados
- **A1**: correção de texto, esforço P, dono `devops-engineer` (o envio do `ci.yml` é do dono). Acrescentar ao comentário de `ci.yml:874-877` e a `changelog.d/v049-ci-bateria-dispatch-sem-parecer.md:2`: "vale para head que contém esta linha; o fecho do AT1 contra head de base antiga é o RB2 (leitor por rodada)". Severidade baixa: o texto exagera o controle e pode levar a ligar a mescla automática sem o RB2.
- **A2**: resíduo do AT1. Severidade média, latente. Correção mínima fora deste PR: o RB2, no leitor dos checks (`bin/forge-fechar:1270-1282` e o disparo da mescla automática). Esforço M. Dono: `devops-engineer`. As sondas foram locais, só `git` e o avaliador do próprio teste:
  - S1 · nome do agregador avaliado como `workflow_dispatch` no `ci.yml` de um head montado sobre `bd671ab8` (commit local `5cc539dd`, fora de qualquer ref) · espera: diferente de `bateria` · obtido: `'bateria'`.
  - S2 · `git merge-tree --write-tree cbb6ddd3 5cc539dd` e depois `git diff --name-only cbb6ddd3 <árvore>` · espera: o diff toca `.github/` (a catraca pediria o rótulo) · obtido: vazio. No `ci.yml` desse merge, o mesmo nome em dispatch é `'bateria (fora de PR)'`, e em `pull_request` é `'bateria'`.
- **Cartão proposto, AT2-CATRACA-OUTRA-BASE** (alta, fora do diff): o leitor de checks do `forge-fechar` conta só check-runs de rodada `pull_request` com este PR e a base `develop` em `pull_requests[]`. Além disso, o filtro `branches:` nos dois workflows, como camada a mais. Dono: `devops-engineer`. Caso de abuso: o CA2 do documento de ataques, e mais o 2.º PR fechado antes do merge.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Testes rodados no head: `tests.test_ci_workflow.BateriaForaDePrNaoTemONomeExigido`, `tests.test_ci_local.EsperaAmarelaNosWorkflows` e `tests.test_ci_workflow.EsperaAmarelaSemNomeIgual` (12 OK), e `tests.test_forge.AntiDuplicacao` (OK). A suíte inteira: o CI do head `cbb6ddd3` (run 49877558132) está todo verde, fora `bateria` e `catraca`, que esperam o parecer e o rótulo. Ausentes do PATH, sem instalar nada: `actionlint`, `zizmor` e `gitleaks`. Os dois primeiros rodam no job de passos do CI (verde).
