# Ataques antes do código: mescla automática na develop (v049 E1.2575, cartão MESCLA-AUTOMATICA-DEVELOP)

Documento de ataques antes do desenho e do código. Não tem frontmatter porque não é parecer de um commit: o parecer da construção vem depois, sobre o head final. Origem: decisão D2 do dono de 16/12 (`docs/pedidos/v049.md`, DECISÃO DO DONO 2026-12-16 09:07): a mescla na develop fica automática quando os checks e os pareceres do head estão verdes. A homolog e a main seguem manuais. Base lida: develop `bd671ab843c37e6c488045da56bd6206873bc16e`, arquivos `.github/workflows/{ci,catraca,pareceres,espera,obsoletas}.yml`, `bin/forge-fechar`, `tests/catraca.py`, `bin/forge-check`, `hooks/parecer.py`, `docs/protecao-de-branch.md`, `docs/adr/0019-parecer-como-status.md` e `docs/identidade-agentes.md`. Só leitura: nenhum comando contra o GitHub, nenhuma sonda executada.

Gatilhos: controles do Forge (portão do merge, catraca, pareceres como status), CI e permissões de workflow, regra com ID mudada (R-FLUXO e a ordem FECHAR-SEM-AUTO-MERGE/FECHAR-NUNCA-AUTO).

## O que segura o merge hoje
- **Servidor:** o ruleset da develop exige `bateria` e `catraca` (`docs/protecao-de-branch.md:24-27`). "Branch atualizada" está desligado (`:23`). O ruleset só olha o nome do check no sha do head: não sabe de qual run, de qual evento nem de qual PR ele veio.
- **CI:** o job `bateria (pareceres)` só roda em `pull_request` (`.github/workflows/ci.yml:655`). Com o parecer faltando, o agregador troca de nome e o check exigido fica ausente (`:873`). Os pareceres valem pelo status publicado pela conta `dona` (`tests/catraca.py:2457-2491`).
- **Mesclador:** `bin/forge-fechar`, rodado pelo `tech-lead` numa sessão com hooks. Ele faz o `forge-check pr` local (passo 1), a 1c, o 2b com o mesmo patch-id, a 6a (conflito com a base que andou) e a 6b (CI da develop verde, um item por vez). Exige todo check-run do head verde, não só os exigidos (`bin/forge-fechar:1262-1263`, `:1270-1298`), mescla preso ao head (`:1309`), acompanha o CI do push e devolve a reversão. Recusa `--armar` (`:233`). O hook recusa `gh pr merge --auto` (`hooks/parecer.py:406-412`).
- **Limite já registrado:** a mesma conta serve a todos os agentes e é a `dona` (`docs/adr/0019-parecer-como-status.md:77`, `:155`). O CI sabe que "a dona publicou", não qual papel publicou. Quem separa os papéis é a sessão, pelos hooks.

## Atacante
- Agente autor com o token de escrita (classic `repo`, sem `workflow`; `docs/token-dos-agentes.md:51`), por erro ou por injeção de prompt. Ele controla a branch, o título, o corpo e novas branches `melhoria/*`. Pode chamar a API com o token (status, `workflow_dispatch`, rerun, PR para outra base) por fora dos hooks.
- Contribuidor de fork e Dependabot, só para os ataques AT12.
- Não estão no modelo: o dono e quem tem `admin`.

## Ataques
"Hoje" quer dizer com o merge pelo `forge-fechar`. "Com a mescla nativa" quer dizer com o `gh pr merge --auto` do GitHub, ou um workflow que mescla quando o ruleset libera.

| # | Quem, como | O que entraria sem aprovação real | Hoje | Com a mescla nativa |
|---|---|---|---|---|
| AT1 | O autor dispara o `ci.yml` na própria branch (`workflow_dispatch`, `ci.yml:29`; o escopo `repo` basta). Nesse evento o job de pareceres é pulado (`:655`), o agregador recebe o nome exato `bateria` (`:873`) e aceita `skipped` fora de `pull_request` (`:897`). | Um check `bateria` verde, do app GitHub Actions e do workflow `CI`, no sha do head, sem nenhum parecer. Como é o check mais novo, cobre o `bateria (suíte verde, falta parecer)` e até um `bateria` vermelho de parecer reprovado. | Latente: o passo 1 do `forge-fechar` roda o `forge-check pr` local e para. | **Alta.** O ruleset aceita o check e mescla sem nenhum dos três pareceres. |
| AT2 | O autor abre um 2.º PR com o mesmo head e base numa `melhoria/*` que já contém a mudança protegida (a catraca diffa contra `HEAD^1`, `catraca.yml:59`). Sem nada protegido no diff, a catraca sai verde no mesmo sha. O filtro de rodada mais nova (`:86-93`) só reprova a rodada do próprio PR. | O `catraca` verde no sha do PR para a develop, sem o rótulo do dono. A mesma classe vale para o `bateria` de outra base (A1 do #1057, `tests/catraca.py:2527`). | A provar. O `forge-fechar` lê os checks por sha (`:1270`), não por PR. | **Alta, se o GitHub tomar o check mais novo do sha** (a hipótese que o próprio `catraca.yml:86` admite). RB2 a torna irrelevante. |
| AT3 | O autor grava pela API um status de commit com o contexto `bateria` ou `catraca` em `success`. O escopo `repo` permite. | O check exigido, se o ruleset não fixar a fonte. | Fechado só com a fonte fixada em GitHub Actions (`protecao-de-branch.md:24-27`, passo 9). A leitura de 30/11 (`:74`) não registra o `integration_id`. | Mesma dependência: precondição RB10. |
| AT4 | O ruleset exige menos que o `forge-fechar`: só `bateria` e `catraca`, contra os três de `CHECKS_EXIGIDOS` (`bin/forge-fechar:207`) e "todo check-run do head verde". | O `bateria (python 3.14)` ou qualquer outro check vermelho do head. | Fechado pelo `forge-fechar`. | **Média**: o nativo só olha os exigidos. |
| AT5 | Os três pareceres aprovam, o `bateria` fica verde e a mescla espera (catraca, fila, CI da develop). Nessa espera, um revisor publica `reprovado`. O `pareceres.yml` só reage a `success` (`pareceres.yml:34`). | O merge com o reprovado mais novo já publicado: o `bateria` verde não é recalculado até um novo push. | Fechado só em parte: o `forge-fechar` relê os checks, mas não os statuses de parecer, logo antes do merge. | **Média.** |
| AT6 | Com a catraca verde, o dono retira o rótulo ou o autor edita o título. A rodada nova fica em série (`catraca.yml`, concorrência por PR), sem o job `catraca` ainda, e o verde velho vale até lá (o comentário em `catraca.yml:80-81` admite isso). | O merge na janela entre o evento e a rodada nova. | Janela estreita (o `forge-fechar` lê os runs antes do merge). | **Média**: o nativo mescla assim que o exigido está verde. |
| AT7 | `parecer: riscos-aceitos` com `docs/security/aceites/<pedido>.md` gravado por quem faz push. O aceite é um arquivo na árvore, sem publicação (`bin/forge-check:1480-1493`, ADR 0019 `:155`). O QA com `aceite_usuario: sim` também passa: no CI a linha do pedido não é conferida, só sai um aviso (`bin/forge-check:1499-1503`). | O risco aceito ou o bug médio de QA "aceito pelo dono" sem que o dono tenha aceitado. | Quem mescla lê. Hoje o dono decide o aceite na conversa. | **Alta**: nada no CI distingue. |
| AT8 | Depois da publicação, o autor envia um commit só em `docs/security/aceites/` (ou em outro arquivo de `docs/security/`). A herança do status (`tests/catraca.py:1435-1447`) aceita todo commit cujo diff fica em `PARECERES` (`:44`, o prefixo `docs/security/` inteiro). | O AT7 depois do parecer: o status de segurança segue valendo no head novo. | O `--esperar-pareceres` já é mais estreito: só `docs/{reviews,qa,security,devops}/<pedido>.md` ou `<branch>.md` (`bin/forge-fechar:44-47`). | **Alta**, junto com o AT7. |
| AT9 | O autor envia código novo depois do verde. | O nativo continua armado em push de quem tem escrita e mescla o head novo quando ele fica verde. Essa garantia depende só do CI do head novo (AT1, AT2 e AT8 continuam valendo). | Fechado por `--match-head-commit` (`:1309`) e pela releitura. | Depende de RB1 e RB2. |
| AT10 | Dois PRs verdes ao mesmo tempo, ou a develop andou sem conflito (sem "branch atualizada"). | Integração não testada: a develop fica vermelha sem nenhum aprovador. É integridade, não um vazamento. | Fechado pela 6a, pela 6b e por um item por vez. | **Média**: o nativo não serializa. |
| AT11 | Depois do verde, o autor troca a base do PR para `homolog` (ou `main`) (evento `edited`). | A promoção fora do caminho manual, contra a D2 ("homolog e main seguem manuais"). | Fechado: o `forge-fechar` mescla só na develop e confere a base. | **Alta** se o armado sobreviver à troca de base. Comportamento do GitHub não lido: o requisito não depende dele. |
| AT12 | PR de fork, PR do Dependabot ou de outro bot. | O fork falha na catraca (`violacao_de_fork`). O Dependabot é dispensado do T1 (`catraca.yml`, `user.login != dependabot[bot]`) e muda ações e dependências. | Fechado pelo humano ou agente que mescla. | Baixa no fork (o autor de fork não arma). **Média no Dependabot**, se alguém armar. |
| AT13 | Mescla feita num workflow com `GITHUB_TOKEN` e `contents: write`. | O push do merge na develop não dispara o `ci.yml` (evento de `GITHUB_TOKEN` não dispara workflow), então o `arvore-envio` e a checagem rápida não rodam. E o token de escrita roda em evento que o PR influencia (`workflow_run`, `status`). | Não existe. | **Alta** se esse for o desenho. |
| AT14 | O PR muda o próprio portão: `ci.yml` (o PR roda a versão da branch, `protecao-de-branch.md:12`), `bin/forge-fechar`, hooks, `tests/config.json` ou o mecanismo da mescla automática. Hoje um commit em `.github/` chega pelo dono (o bot não tem `workflow`) e passa a valer no head. | O PR que afrouxa o portão e se mescla sozinho, pelo portão que ele mesmo afrouxou. | A catraca pede o rótulo para os protegidos (`tests/catraca.py:48-52`). | **Alta** junto com a D4 (rótulo posto pelo Jarvis, que usa a mesma conta da `dona`): nenhuma mão humana no afrouxamento. |
| AT15 | A D3 (trilha rápida, CI só dos afetados) junto com a D2. | O "check verde" com a suíte parcial e mesclado sem pessoa. A volta automática vira a única rede. | Não existe. | Média: depende do desenho da D3. |

## Requisitos bloqueantes para o desenho
Cada RB fecha os ataques citados. O desenho mostra, por RB, a linha que o cumpre e o teste que o prova.

- **RB1 · o mesclador é o `bin/forge-fechar`** (fecha AT4, AT9, AT10, AT13). A mescla automática dispara o mesmo `forge-fechar` (cadeia completa: 1, 1c, 2b, 4, 5, 6a, 6b, merge preso ao head, merge commit e acompanhamento do CI com reversão) quando ele detecta o verde. Ficam fora: o `gh pr merge --auto` nativo e o merge por `GITHUB_TOKEN` em workflow. Seguem valendo a recusa de `--auto` em `hooks/parecer.py:406-412` e o `--armar` recusado (`bin/forge-fechar:233`). O "Allow auto-merge" do repositório fica desligado. Quem automatiza é o disparo, não o merge.
- **RB2 · check provado pela rodada, não pelo nome** (fecha AT1, AT2, AT3). Cada check exigido (`bateria`, `bateria (python 3.14)`, `catraca`) só conta se o check-run pertence a uma rodada que cumpre tudo isto:
  - o caminho do workflow é `.github/workflows/ci.yml` ou `.github/workflows/catraca.yml`;
  - o evento é `pull_request`;
  - `pull_requests[]` contém este PR com a base `develop`;
  - `head_repository` é este repositório e `head_sha` é o head conferido;
  - é a tentativa mais recente.

  Run de `workflow_dispatch`, de `push`, de outro PR no mesmo sha ou status de commit não contam. O ligamento já existe no `scripts/arvore-testada.py --do-pr` e pode ser reusado. Para o AT1, além disso, o agregador do `ci.yml` em `workflow_dispatch` sai sempre com um nome diferente de `bateria`, ou o `workflow_dispatch` some do `ci.yml`. Quem implementa é o `devops-engineer`, e o envio é do dono.
- **RB3 · releitura no instante do merge, depois da última espera** (fecha AT5, AT6, AT11). Pelo número do PR:
  - o estado é `OPEN` e não é rascunho;
  - a base é `develop`;
  - o head é o conferido, com `head.repo` igual a `base.repo`;
  - o título não tem `[afrouxa-regra`;
  - nenhum rótulo `afrouxa-regra` foi pedido nem aplicado;
  - nenhuma rodada de `ci.yml` ou de `catraca.yml` do head está `queued` ou `in_progress`;
  - nos contextos `parecer-review`, `parecer-qa` e `parecer-seguranca` (e `parecer-devops` quando exigido), o status mais novo da `dona` está em `success` nos commits do PR.

  Qualquer divergência ou leitura que falhe para sem merge (falha fechada).
- **RB4 · fora do automático, com merge manual** (fecha AT14). Todo PR que se enquadra em qualquer um destes casos:
  - a catraca pediu ou pede o rótulo;
  - o título traz `[afrouxa-regra`;
  - o diff toca algum prefixo de `tests/catraca.py:48-52`: `.github/workflows/`, `.github/rulesets/`, `.github/CODEOWNERS`, `.github/dependabot.yml`, `.githooks/`, `tests/catraca.py`, `tests/neutralidade.py`, `hooks/conformidade.py`, `hooks/parecer.py`, `hooks/_comum.py`, `bin/forge-check`, `bin/forge_pareceres.py`, `bin/forge_autorizacao.py`, `bin/forge_tamanho.py`, `bin/forge_check_`, `.github/pareceres-lista-fechada.json`, `scripts/arvore-testada.py`, `scripts/conferir-release.py`;
  - ou toca algum destes: `.github/` inteiro, `hooks/` inteiro, `bin/forge-fechar`, `scripts/promover-homolog.py`, `tests/config.json`, `docs/regras/`, `docs/security/aceites/`, `.claude-plugin/`, e o código do próprio disparo automático.

  A D4 não muda isso: rótulo posto por agente nunca libera o automático.
- **RB5 · só `aprovado`** (fecha AT7). O último parecer de cada tipo exigido diz `parecer: aprovado`. Vão para o merge manual do dono: `riscos-aceitos`, QA com `aceite_usuario: sim` e QA com `bugs_medios` ou `bugs_baixos` maior que 0.
- **RB6 · herança estreita** (fecha AT8). Entre o `commit:` publicado e o head, só entram commits de um pai que mudam os arquivos de parecer do pedido com o nome exato, na forma do `--esperar-pareceres` (`bin/forge-fechar:44-47`, A ou M, 100644). `docs/security/aceites/` e qualquer outro arquivo param o automático.
- **RB7 · um por vez e develop verde** (fecha AT10). A 6a e a 6b continuam. Uma trava global da mescla automática (não só a trava por PR) garante um merge por vez. Develop vermelha, ou reversão pendente, suspende o automático até o verde.
- **RB8 · só a develop** (fecha AT11 e AT12). O destino é uma constante no código, sem argumento nem ambiente. O caminho automático recusa `--promover`, `--lote`, `--laco` e `--corte`, head fora de `melhoria/*`, fork, autor `dependabot[bot]` ou outro bot, e PR em rascunho.
- **RB9 · sem poder novo no CI** (fecha AT13). Nenhum workflow ganha `contents: write` ou `pull-requests: write` para mesclar, e nenhum `pull_request_target`, `workflow_run` ou `status` mescla. Os testes de fixação de permissões (`tests/test_espera_amarela.py`) seguem como estão.
- **RB10 · precondições do servidor, lidas só por GET antes de ligar e no diário** (fecha AT3 e AT4). Valem para cada ruleset que alcança a develop (`rules/branches/develop` e `rulesets/<id>`):
  - `bateria`, `bateria (python 3.14)` e `catraca` exigidos, com `integration_id` do GitHub Actions;
  - `bypass_actors` vazio;
  - `enforcement` em `active`;
  - o "Allow auto-merge" do repositório desligado.

  Campo ausente é "não verificado", e o automático não liga. Quem configura é o dono (`R-CONFORMIDADE`).
- **RB11 · interruptor e registro do dono.** Uma chave que só o dono muda (fora do alcance do token dos agentes) desliga o automático. Cada mescla automática grava uma linha com: o PR, o head, os ids das rodadas que provaram cada check e, por parecer, o sha do comentário publicado. É uma linha só, sem texto livre.
- **RB12 · ligação com a D3.** Enquanto a D3 estiver no piloto, a mescla automática exige o `bateria` da suíte inteira. Se o desenho da D3 trocar o check, a lista do RB2 muda junto, com parecer de segurança. O PR de reversão automática passa pelos mesmos portões e não pula nenhum.

Risco residual para o dono (`R-DECISAO`): a mesma conta para os agentes e a `dona` (ADR 0019 `:77`). Com RB1 ele fica igual ao de hoje: a mescla automática não piora, mas também não separa o autor do revisor no servidor. Isso só fecha com a identidade própria dos agentes (G4).

## Casos de abuso (para o `qa-engineer` escrever como teste)
Formato: entrada · caminho · esperado.
- CA1 · run de `workflow_dispatch` do `ci.yml` com `bateria` em success no head, e o run do PR com `bateria (suíte verde, falta parecer)` · da leitura dos check-runs até a prova por rodada (RB2) · não mescla e diz "check sem rodada de PR".
- CA2 · `catraca` em success no head, vindo de um run de outro PR (outra base) · RB2 · não mescla.
- CA3 · status de commit `bateria` em success, criado por token · RB2 · ignorado, não mescla.
- CA4 · `bateria (python 3.14)` vermelho e os outros dois verdes · RB2 e o `forge-fechar` · não mescla.
- CA5 · os três aprovados e verdes, depois `parecer-seguranca` em failure, mais novo, publicado pela `dona` · RB3 · não mescla.
- CA6 · catraca verde e um evento `unlabeled` com rodada `queued` · RB3 · espera ou para, não mescla.
- CA7 · base do PR trocada para `homolog` depois do verde · RB3 e RB8 · para.
- CA8 · parecer de segurança `riscos-aceitos` com o aceite na árvore · RB5 · vai ao manual.
- CA9 · QA `aprovado` com `aceite_usuario: sim` e `bugs_medios: 1` · RB5 · vai ao manual.
- CA10 · commit depois da publicação só em `docs/security/aceites/<pedido>.md` · RB6 · para.
- CA11 · diff com `hooks/parecer.py`, com `.github/workflows/ci.yml` ou com `bin/forge-fechar`, cada um num PR · RB4 · vai ao manual, mesmo com rótulo.
- CA12 · título com `[afrouxa-regra: R-QA]` e rótulo aplicado · RB4 · vai ao manual.
- CA13 · dois PRs verdes ao mesmo tempo · RB7 · mescla um. O outro espera o CI da develop e refaz a 6a.
- CA14 · develop vermelha no topo · RB7 · nenhum merge automático.
- CA15 · PR de fork e PR do `dependabot[bot]`, com tudo verde · RB8 · não mescla.
- CA16 · interruptor do dono desligado · RB11 · nenhum merge automático, com a linha do motivo.
- CA17 · ruleset lido sem `integration_id` ou com `bypass_actors` não vazio · RB10 · o automático não liga.

## Sondas
Nenhuma foi executada. AT1, AT2, AT6 e AT11 dependem de como o GitHub escolhe o check do sha e trata o armado. Sondá-los pede um repositório descartável provado, nunca o do Forge. RB2, RB3 e RB8 foram escritos para não depender dessa resposta: o desenho que os cumpre dispensa a sonda.

## Ferramentas
Só leitura de arquivos e `grep`. Não rodei `zizmor`, `actionlint` nem `gitleaks`: nenhum workflow mudou nesta etapa. A leitura dos rulesets (RB10) é do dono, por GET.
