# Proteção de branch no GitHub: passo a passo para o dono (Forge)

Público: o dono do repositório. Origem: decisão do dono (F8): `develop`, `homolog` e `main` só recebem merge com a bateria e a catraca verdes, **valendo também para o dono**. Desenho: ADR 0008, seção "Servidor". O time entrega este texto; **quem configura é o dono** (`R-CONFORMIDADE`): nenhum agente altera proteção nem ruleset, nem chama a API de escrita, nem recebe ou cola token para isso (`skills/ci-cd/SKILL.md`). Feito uma vez; refaça só se um nome de job mudar.

Por que existe: sem o servidor barrando, o PR é mesclado com o check ainda rodando ou vermelho, e o `--no-verify` e o site passam pelo hook local (`R-MAIN`, `R-VERIFY`).

## Antes de começar
- O repositório precisa aceitar rulesets. Em repositório privado no plano gratuito, a proteção **não existe**; subir de plano custa dinheiro e é decisão do dono (`R-CUSTO`). Sem decisão, o repositório fica sem esta camada, e o time diz isso em vez de propor atalho pago.
- Os workflows exigidos rodam em todo PR, sem filtro de caminho no gatilho (o `.github/workflows/ci.yml` pula passo, nunca usa `paths-ignore`): com filtro, o check exigido fica pendente para sempre e a pressão leva ao desvio.
- O PR roda a versão do workflow da própria branch. Mudança em `.github/` passa pelo parecer do `devops-engineer` e do `security-engineer` (`R-REVIEW`, `R-SEGURANCA`) antes do merge.

## Ruleset `portoes`
Repositório > Settings > Rules > Rulesets > New ruleset > New branch ruleset. Um passo por linha:
1. Name: `portoes`.
2. Enforcement status: **Active**. O modo Evaluate aparece como configurado, mas não barra.
3. Bypass list: **vazia**, sem ator de bypass: nem o papel de administrador, nem o dono, nem o bot. Foi o desvio de administrador que deixou passar o merge com o check pendente.
4. Target branches: Add target > Include by pattern, uma entrada para cada: `develop`, `homolog` e `main`.
5. Marque **Restrict deletions** (bloqueio de deleção).
6. Marque **Block force pushes** (bloqueio de force push).
7. Marque **Require a pull request before merging**. Não marque aprovação obrigatória de revisor: a decisão é "checks verdes", e o bot não aprova o próprio PR.
8. Marque **Require status checks to pass**. Deixe **Require branches to be up to date before merging** desmarcado (decisão do dono, E8 da 0.45.6): o servidor fica como está (D1 do dono para a BP2) e o novo teste sempre que a base anda (D3) é da fila da `R-FLUXO`, à mão pelo `tech-lead` até a I4 (`skills/trabalho-em-paralelo/ritmo-e-corte.md`); em `melhoria/*`, se a base andou sem conflito, o próprio `bin/forge-fechar` a traz por merge e reenvia (passo 2b, H4). A garantia é o CI contra a base real: o do PR roda sobre o merge com a base, o `bin/forge-fechar` para quando o `git merge-tree` acusa conflito com a base que andou (passos 2b e 6a, `docs/fechamento-integrador.md`) e o CI de `push` em `develop`, `homolog` e `main` confere cada merge.
9. Em "Add checks", acrescente os dois abaixo e, em cada um, deixe a fonte (Source) fixada em **GitHub Actions**. Sem a fonte fixada, um status gravado por token com o mesmo nome vale como verde.
- Check exigido: `bateria`
- Check exigido: `catraca`
10. Create.

Os nomes são os `name:` dos jobs em `.github/workflows/ci.yml` e `.github/workflows/catraca.yml`; um teste confere que continuam existindo.

Espera não é vermelho (F1-ESPERA-NAO-E-VERMELHO, v0481 E47.1): quando só falta o parecer aprovado (ausente ou de um commit anterior) ou, num PR com `[afrouxa-regra` no título, só falta o rótulo do dono, o `tests/catraca.py` sai com 3 e o job agregador passa a se chamar `bateria (suíte verde, falta parecer)` ou `catraca (conferência verde, falta rótulo)` (nome próprio, nunca o do status pendente `bateria (espera parecer)` ou `catraca (espera rótulo)` que o `espera.yml` grava: dois checks de mesmo nome, um pendente e um verde, enganavam quem lia o PR, ESPERA-AMARELA-RECOMENDADOS, v049 E1.83). O check exigido de nome exato não aparece e fica pendente (amarelo, "Expected"), ainda barrando a junção; a lista de checks exigidos não muda. Defeito (teste, conflito, regra quebrada sem o título, parecer que reprova, custo, falha do git ou da API) segue vermelho, com o nome exato: o sufixo só entra com todos os jobs de que o agregador depende em success (E47.6), e a espera do rótulo só vale com as execuções do PR, o PR e o git respondendo. A espera dos pareceres se decide pelo caminho do parecer, não pelo texto da linha: nome de arquivo que imita a linha de espera não a forja. O parecer reprovado também é espera quando o autor já respondeu (PARECERES-ESPERA-AMARELA, v048 E14.491): o `commit:` dele existe, está na história do head e, depois dele, algum commit do autor (sem merge e fora da base) muda arquivo fora dos pareceres e do quadro; vale misturado com outro portão ausente ou desatualizado. Reprovado do head (ou só com parecer depois dele), `commit:` fora da história do head, o que veio só pelo merge da base e falha do git seguem vermelho. Se o último check exigido do head não está num estado da lista fechada (nenhum, `failure`, `cancelled`, `timed_out`, `action_required`, `stale`), a espera vira vermelho: verde de um run anterior (o rótulo saiu, a base mudou), pulado, neutro ou um run ainda em andamento no mesmo head não valem por ela. Limite: um run cancelado por outro mais novo deixa o check exigido vermelho no mesmo head até um run sem espera. O script roda da base: o rc 3 só vale depois de mesclado.

Espera aparece em andamento, nunca verde (PARECERES-ESPERA-AMARELA, v048 E14.620, desenho B2 do parecer de segurança): o agregador renomeado (`bateria (suíte verde, falta parecer)`, `catraca (conferência verde, falta rótulo)`) sai verde, e na lista do PR isso parecia pronto com o merge bloqueado; por isso o nome dele nunca é o do status pendente. O workflow `.github/workflows/espera.yml` (por `workflow_run` concluído de CI ou de Catraca, de PR do próprio repositório, fora Dependabot e fork, sem checkout; não espera nem segura máquina, ESPERA-NAO-SEGURA-MAQUINA, v048 E14.1151: olha os jobs do run uma vez e termina em segundos) e grava no head o status `bateria (espera parecer)` ou `catraca (espera rótulo)` como `pending` (amarelo) assim que o job agregador de nome próprio de espera passa, e `success` sobre o `pending` antigo quando o run termina verde com o agregador de nome exato passado; sem espera nem `pending` antigo não grava nada, e API que não lê é vermelho. É o único workflow do fluxo com `statuses: write` (job só, sem checkout nem outra ação, só esses dois contextos, só `pending` ou `success`, só o head do evento); o `ci.yml` e o `catraca.yml`, que rodam o código do PR, seguem sem nenhuma escrita, presos por `tests/test_espera_amarela.py` (os 9 itens de fixação). Nunca grava o contexto exato `bateria` nem `catraca`: o check exigido segue ausente e barrando. O gatilho de conclusão de workflow só lê o arquivo da `main`: o amarelo só aparece depois da release (o repositório é público: minutos de Actions sem custo). Limite: o check run verde com o nome próprio de espera continua na lista ao lado do status amarelo, mas com outro nome (esconder o verde pede `checks: write`, que o parecer recusou); `tests/test_ci_workflow.py` prende os nomes (o do job nunca igual ao do status, o gatilho do pending igual ao nome do job, os exigidos `bateria`, `bateria (python 3.14)` e `catraca` intactos). Janela de transição: o `espera.yml` só vale da `main`, então entre a junção na `develop` e a release o da `main` ainda procura o nome antigo e o amarelo some; o check exigido segue ausente e barrando, nunca verde.

F6 (v0481): a suíte do PR roda uma vez, no Python 3.12; o agregador `bateria (python 3.14)` agora só junta a instalação e a fumaça. Os dois checks exigidos acima não mudam de nome. O `.github/workflows/diario.yml` (suíte no 3.14, e2e no 3.12 e mutantes, uma vez por dia na `develop`) não é check exigido: se quebra, abre uma issue.

F6, corte do envio (v0481 E32.9): no push na `develop`, o job `arvore-envio` (`scripts/arvore-testada.py --do-pr`) pula a suíte quando o commit é o merge de um PR do próprio repositório com a mesma árvore do head e o run do `ci.yml` desse PR (evento `pull_request`, mesmo `head_sha` e ramo, base `develop`, base do PR ancestral do head) tem o job `bateria` em success na tentativa mais recente; o agregador `checagem rápida (push na develop)` aceita as pernas puladas só com esse job em success. Sem a prova, a suíte roda inteira; com o próprio job `arvore-envio` em erro ou falha (checkout, preparo), as partes ficam puladas e o agregador sai vermelho, sem suíte. A ligação do run ao PR é pelo `head_sha` e pelo `head_branch` do PR (a lista `pull_requests` do run fica vazia depois do merge); PR de fork não prova (head de outro repositório). O check `bateria` solto (de outra base, outro workflow ou criado pela API) não prova.

## Ruleset `main-do-dono`
1. New branch ruleset, Name: `main-do-dono`, Enforcement status: **Active**.
2. Target branches: só `main`.
3. Marque **Restrict updates**.
4. Bypass list: só o dono, com o modo **For pull requests only**. O dono mescla o PR da `homolog` na `main`, nunca por push direto, e este ruleset não tira a exigência dos checks do `portoes`.
5. Create.

## Conferência (só leitura)
Depois de configurar, o dono roda, para cada `<b>` entre `develop`, `homolog` e `main`:

`gh api repos/<dono>/<repo>/rules/branches/<b>`

A resposta lista as regras: `pull_request`, `required_status_checks` com os dois checks, `non_fast_forward` e `deletion`. Para ver a lista de bypass, abra o ruleset na página de rulesets, como administrador: ela precisa estar vazia no `portoes`. O comando não escreve nada. O `forge doutor` não lê a lista de bypass: uma regra de PR com desvio de administrador parece protegida e não está.

## Tirar o bypass de um ruleset que já existe (a `develop` está com exceção)
Estado registrado no quadro de 15/11 (AV1-BYPASS-RULESET): o ruleset `checks-obrigatorios-develop-main`, que atinge a `develop`, tem um ator na lista de bypass com o modo **Always**. Depois desse registro, o dono mesclou PRs direto nela, sem esperar o CI (sete merges, #680 a #715, em três dias, dois com a `develop` quebrada); a data dos merges é posterior a 15/11. Texto pedindo lista vazia não tirou o ator; só o dono tira, uma vez, pela interface:
1. Repositório > Settings > Rules > Rulesets. Anote cada ruleset que alcança a `develop`: o `checks-obrigatorios-develop-main` (o do bypass Always), o `portoes` e qualquer outro. Não escolha à mão pelo nome nem pelo alvo que cita `develop`: pegue a lista pela leitura abaixo (`rules/branches/develop`), que traz os rulesets que alcançam a branch, inclusive por `~ALL`, `~DEFAULT_BRANCH` ou curinga.
2. Abra cada um, como administrador, e olhe **Bypass list**. Remova cada ator listado (papel de administrador, o dono, app, bot). A lista tem de ficar **vazia**; trocar Always por "For pull requests only" **não basta** no `portoes`, porque o merge do PR com check vermelho é justamente o desvio.
3. Confirme **Enforcement status: Active** (Evaluate não barra) e `develop` entre os alvos. Salve.
4. Se outro ruleset alcança a `develop` com bypass próprio (o `checks-obrigatorios-develop-main` ou um terceiro, inclusive de alvo `~ALL`, `~DEFAULT_BRANCH` ou curinga), repita nele. O `main-do-dono` não alcança a `develop` e mantém o bypass "For pull requests only" só para a `main`.
5. Confira pela leitura abaixo e anote a data e o resultado no histórico do pedido.

Efeito esperado: nenhum merge na `develop` sem `bateria` e `catraca` verdes, inclusive o do dono; o botão de merge fica desabilitado com check pendente ou vermelho.

## Conferência de bypass (só leitura)
1. Ache os rulesets que alcançam a `develop`, pelo endpoint que já aplica include e exclude:

`gh api repos/<dono>/<repo>/rules/branches/develop`

Cada regra da resposta traz `ruleset_id`; a lista de ids vem daí, não de `rulesets` filtrado à mão. É só leitura (GET, sem método nem campo). Cobre o ruleset do bypass Always (`checks-obrigatorios-develop-main`), o `portoes` e qualquer outro, mesmo de alvo `~ALL`, `~DEFAULT_BRANCH` ou curinga.

2. Para cada `ruleset_id`:

`gh api repos/<dono>/<repo>/rulesets/<id>`

Na resposta, `bypass_actors` tem de ser `[]` em todos os que alcançam a `develop` (o `checks-obrigatorios-develop-main` e o `portoes`; só o `main-do-dono` pode ter bypass, e só na `main`), `enforcement` tem de ser `active`, e `conditions.ref_name` tem de alcançar a `develop`: o `include` cita `develop`, `~ALL`, `~DEFAULT_BRANCH` ou um padrão que a case, **e o `exclude` não a tira**. Confira o `exclude` também: ruleset que a exclui não a alcança, e o que a inclui por curinga com bypass não escapa. Se vier `current_user_can_bypass`, o esperado para a conta que mescla é `never`. A auditoria diária (AE8.2 do pedido MELHORIAS-ANTI-ERRO) passa a ler esses campos; até ela entrar, a conferência é do dono. Campo ausente é "não verificado", nunca "sem bypass".

## Develop vermelha sem bypass (saída pelo conserto)
Sem bypass, a `develop` vermelha não se conserta empurrando nem mesclando por fora. A saída é o modo conserto da BP2 (`R-FLUXO`; "Conserto da integração vermelha" em `skills/trabalho-em-paralelo/ritmo-e-corte.md`, decisão D2 do dono):
1. PR de conserto numa branch `melhoria/*`, com o diff ligado ao vermelho (toca o arquivo do teste que falhou, um arquivo mudado desde o último verde, ou reverte o merge do intervalo).
2. O CI do PR roda a bateria e a catraca inteiras, e cada teste que falhou no vermelho roda e passa nele. Nada é pulado nem dispensado.
3. O `tech-lead` confere as condições do conserto, mescla preso ao head revisado e acompanha o CI de `push` da `develop` até o verde; sem verde, a `develop` segue fechada para o resto.
4. No Forge, o `bin/forge-fechar` passa a conferir o conserto (BP2 I1 e I4); até lá o `tech-lead` confere à mão. O dono espera a bateria como em qualquer PR: o custo é o tempo de uma rodada.
5. Se a `develop` ficar vermelha por mais de 4 h, em dois episódios, sem saída por esse caminho, o dono decide de novo sobre o bypass (`R-DECISAO`); antes disso o time não propõe atalho.

## Develop: apagar e reescrever o histórico já são proibidos (v048 E14.792)
Estado lido só por GET em 30/11 (`rulesets` e `rules/branches/develop`): nada a aplicar.
- `rules/branches/develop` lista `required_status_checks` do ruleset 26701749 (`checks-obrigatorios-develop-main`, alvos `develop` e `main`, `bypass_actors` vazio) e `deletion` e `non_fast_forward` do ruleset 28232670 (`develop-sem-envio-forcado-nem-apagar`, ativo desde 27/11, `bypass_actors` vazio).
- O 25432260 (`merge-commit-homolog-main`, ativo) cobre `homolog` e `main`; o 27992073 (`tags-v-imutaveis`) é de tags; o 24947028 (`mainRuleset`) está `disabled`.
- Só o 26701749 e o 28232670 tocam a `develop`. Não há PUT a fazer; mexer no 26701749 atingiria também a `main` (alvo duplo).
- Desligar o 28232670 reabre apagar e reescrever a `develop`: decisão do dono (`R-CONFORMIDADE`). Com ele ativo, force push é recusado também para o dono; erro no histórico se conserta por PR de reversão.

## Limites
- Repositório privado no plano gratuito: veja "Antes de começar".
- Sem "branch atualizada com a base" (passo 8), o servidor não barra o PR testado sobre uma `develop` velha. Quem barra é a fila da `R-FLUXO` (decisão D1 do dono para a BP2, 20/11: sem mudar endereço nem ruleset). Até a I4 entrar no `bin/forge-fechar`, ela é à mão, pelo `tech-lead` (`skills/trabalho-em-paralelo/ritmo-e-corte.md`): hoje o passo 6a só para no conflito e não retesta sobre a base que andou; merge sem essa conferência não passa pela fila, e a quebra sem conflito só aparece no CI de `push` da `develop`. Reabre quando o Forge for para uma organização: lá, a fila nativa do GitHub (BP9).
- A interface do GitHub muda; a conferência por `gh api` não depende dela.
- Com o ruleset ligado e sem desvio, o próprio dono espera a bateria. É o que a decisão pede.
