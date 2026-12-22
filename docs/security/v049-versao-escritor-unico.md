---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: 60a7ac9470eb81405fe48680cee848585cabf69c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049, PR 1646 (FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, PR-1c1), revalidação da volta 2

Etapa E1.3250, depois da volta 2 (E1.3268). A rodada anterior (aprovado em f16b22c60, commit 94cc5966d) fica no git. Delta lido por `forge-check parecer delta`: f16b22c60..60a7ac947 (commits 2773a2005 e 60a7ac947). No domínio, só `bin/forge-changelog`: `DOIS_PONTOS_PARECIDOS` `:44`, `tem_marca` `:56-60`, `conferir_marcas_novas` `:451-455`. Também lidos: `tests/test_changelog_guarda.py` (28 casos, verdes localmente) e `tests/mutantes/v049-versao-escritor-unico-6.json`.

## Gatilhos
Gatilhos: controle da fábrica (escritor único da marca de release), analisador de entrada (fragmento e CHANGELOG.md), CI do PR (`conferir`).

## Achados
- A4 (recomendado) bin/forge-changelog:455 · O conferir confia em qualquer tag vX.Y.Z. Com tag criada no commit do PR (o ruleset de tags bloqueia só a mudança e a remoção, não a criação), versão 0.3.0, bin/ tocado e a marca: rc 0. Correção: só contar tag alcançável de origin/main, com falha fechada.
- A5 (recomendado) bin/forge-changelog:44 · não explorável: o leitor aceita só a linha exata. A lista de dois-pontos parecidos é incompleta (U+02F8 e U+205A dão rc 0), e a entrada U+FE30 não tem efeito, porque o NFKC a leva a `..` antes da tradução.

## Sondas

## Detalhe dos achados
Estado dos achados anteriores:
- **A1 e A2:** continuam corrigidos. As sondas da rodada anterior seguem recusadas.
- **A3: corrigido.** Com `/tmp/claude-0/s/539871662874/scratchpad/seg-1646/s3.sh` apontada para esta cópia, `bump-manual` dá rc 1, com a mensagem "'Guarda: não' da versão 0.2.1 recusado: desde v0.2.0 a release toca caminho de guarda (bin/x)" (`:455`). `bump-outra-secao`, `mover`, `cabecalho-falso`, `crlf`, `ls` e `tab` também dão rc 1. O corpus legítimo (`legit` e `legit-guarda`) dá rc 0. `no-cabecalho` e `cirilico` dão rc 0, como na rodada anterior, porque nenhum deles é a linha exata. Coincide com o que o autor relatou.

Procura de desvio novo (`/tmp/claude-0/s/539871662874/scratchpad/v049-seguranca/s4.sh <caso>`, em repositório descartável e sem rede). A versão que não segue X.Y.Z é recusada com rc 1 nestes casos: sufixo `-rc.1`, espaço antes e (pela recusa do cabeçalho) escape `\u0030` no JSON e chave `version` duplicada. Também dão rc 1: o zero à esquerda (`0.02.1`, que mede desde v0.2.0 e toca bin/), a versão alta (`99.0.0`, medida desde a maior tag) e a versão abaixo de todas as tags (sem tag anterior, a checagem falha fechada). A regex é só ASCII e roda antes do `int()`, por isso dígito Unicode não passa.

**A4** (baixa a média; esforço P; dono `forge:tech-lead`; a parte do ruleset é do usuário, pelo Jarvis, com `forge:devops-engineer`). Evidência: `:455` chama `conferir_sem_guarda`, que usa `tag_anterior` (`:228-233`). Essa função pega a maior tag `vX.Y.Z` menor que a versão, sem olhar de onde a tag vem. O ruleset `tags-v-imutaveis` tem só as regras `update` e `deletion`, e o `.githooks/pre-push` (`:156`) barra só mover a tag. Caminho de ataque: um autor com envio ao remoto (Q4) cria `v0.2.9` num commit do PR que já toca bin/, sobe a versão para 0.3.0 e escreve a marca. O CI faz checkout com `fetch-depth: 0` e mede de `v0.2.9` até o commit de integração. Se a branch estiver em dia com a develop, o diff não toca guarda. Sonda `s4.sh tag-forjada`: rc 0. O controle sem a tag (`tag-forjada-ctl`) dá rc 1. O ataque deixa rastro visível e permanente (tag imutável) e exige criar tag no remoto, que os agentes não fazem pelo hook. Por isso o achado é recomendado. Correção mínima: em `tag_anterior`, só contar tag com `git tag --merged origin/main` e falhar fechado quando a ref faltar. As tags reais (v0.50.4 e anteriores) são alcançáveis de `origin/main` e não da develop, por isso `--merged <base>` quebraria o fluxo legítimo. O teste do autor (`legit-guarda`) precisa pôr a tag num commit da main simulada. Endurecimento opcional (decisão do usuário): no ruleset, a regra `creation` em `refs/tags/v*`, com exceção para o release.yml.

**A5** (informativa; esforço P; dono `forge:tech-lead`). O V1.1a casa só `linha == LINHA_SEM_GUARDA` (`:447`), e o leitor previsto (PR-1c2) também. Assim, `Guarda˸ não` (U+02F8) sob o cabeçalho da versão do PR (rc 0 em `s4.sh colon`) não é marca para ninguém. Lista completa dos caracteres com forma de dois-pontos que `tem_marca` não detecta: U+02D1, U+02F8, U+0705, U+0706, U+0707, U+0708, U+0709, U+1365, U+1366, U+1804, U+205A, U+2982, U+A6F4, U+10782, U+12471, U+12472, U+1DA8A. A entrada U+FE30 da `:44` só terá efeito se a tradução vier antes do NFKC, que leva U+FE30 a `..`. Ampliar o casamento para "pontuação depois de guarda" foi descartado: recusaria prosa legítima ("de guarda.", "guarda)").

CI do head 60a7ac947: os checks de suíte (1-10), instalação, mutação das oito specs do diff, bateria (passos, python 3.14 e verificações longas) e teto de pulados estão concluídos e verdes. A catraca está verde na repetição. A `bateria (pareceres)` espera este parecer. Depois do head, o remoto tem só os commits dos pareceres de QA e review.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: sondas em repositório descartável no scratchpad, sem rede; leitura do ruleset pela API (só leitura). Lacuna: gitleaks e zizmor fora do PATH. O delta não toca workflow nem traz credencial.
