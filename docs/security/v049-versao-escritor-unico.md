---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: 316da9a2bf9095ccc7e3222d48d15e7914e7d5b7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049, PR 1646 (FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, PR-1c1), revalidação da volta 3

Etapa E1.3250, depois da volta 3 (E1.3273). A rodada anterior (aprovado em d29c5ce55, commit 60a7ac947) fica no git. Delta lido por `forge-check parecer delta`: 60a7ac947..316da9a2b (commits a0b2e67d2 e 316da9a2b). No domínio, só `bin/forge-changelog`: `tag_anterior` `:228-234` passa a listar `git tag --list --merged origin/main v*`. Também lidos: `tests/test_changelog_guarda.py` (30 casos, verdes localmente; dois novos para o A4 e o ajuste de origin/main nos testes de forma e de ordem) e `tests/mutantes/v049-versao-escritor-unico-6.json` (mutante novo que tira o `--merged`).

## Gatilhos
Gatilhos: controle da fábrica (escritor único da marca de release), analisador de entrada (fragmento e CHANGELOG.md), CI do PR (`conferir`).

## Achados
- A4 (recomendado) bin/forge-changelog:231 · Correção incompleta: `--merged origin/main` resolve o nome pela ordem do git, e uma tag `origin/main` (o ruleset cobre só refs/tags/v*) passa à frente de refs/remotes/origin/main. Com ela e v0.2.9 no commit do PR: rc 0. Correção: `refs/remotes/origin/main` por extenso e um teste.
- A5 (recomendado) bin/forge-changelog:44 · não explorável: o leitor aceita só a linha exata. A lista de dois-pontos parecidos é incompleta (U+02F8 e U+205A dão rc 0), e a entrada U+FE30 não tem efeito, porque o NFKC a leva a `..` antes da tradução.

## Sondas
- S1 · `bash /tmp/claude-0/s/539871662874/scratchpad/v049-seguranca/s5.sh tag-ambigua` (tag v0.2.9 e tag `origin/main` no commit do PR que toca bin/, versão 0.3.0 com a marca) · espera: rc 1 · obtido: rc 0
- S2 · `s5.sh tag-ambigua-ctl` (só a tag `origin/main`, sem v0.2.9) · espera: rc 1 · obtido: rc 1
- S3 · `s5.sh head-ambigua` (branch local `origin/main`; não chega ao CI, que só traz branches como refs/remotes/origin/*) · espera: rc 1 · obtido: rc 0

## Detalhe dos achados
**A4: parcialmente corrigido.** O caso original fecha. Com origin/main na base, `s5.sh forjada` (v0.2.9 no commit do PR) dá rc 1 com "desde v0.2.0 a release toca caminho de guarda (bin/x)". O controle (`ctl`) também dá rc 1. `tag-na-main` (v0.2.9 na ponta da main) dá rc 1 e mede desde v0.2.9 sem ganho. `sem-main` dá rc 2 (falha fechada). A `s4.sh tag-forjada` e a `tag-forjada-ctl`, que não têm origin/main, dão agora rc 2, a falha fechada esperada.

Desvio novo (S1). O `git` resolve `origin/main` nesta ordem: refs/, refs/tags/, refs/heads/ e só depois refs/remotes/. O ruleset `tags-v-imutaveis` inclui só `refs/tags/v*`, com as regras `update` e `deletion` (lido pela API). O `.githooks/pre-push` (`:171`) aceita qualquer `refs/tags/?*`. O CI faz checkout com `fetch-depth: 0` e traz as tags. Caminho de ataque: o mesmo autor com envio (Q4) do A4 envia uma tag `origin/main` e a `v0.2.9` no commit do PR. No CI, `--merged origin/main` passa a medir a partir da tag (o git só avisa "refname is ambiguous" no stderr, que o `git()` de `:48` engole com rc 0), e a marca passa com bin/ tocado. O perfil e o rastro são os mesmos do A4, por isso ele continua recomendado. A branch `origin/main` (S3) não chega ao CI. A `refs/remotes/origin/main` adulterada na cópia local dá rc 0, mas só engana quem a adultera: o portão é o CI, que busca o remoto do zero.

Correção mínima (esforço P; dono `forge:tech-lead`). Em `:231`, troque `"origin/main"` por `"refs/remotes/origin/main"`. Nas sondas S1 e S3, com o nome por extenso, `git tag --list --merged refs/remotes/origin/main 'v*'` lista só v0.2.0. A falha fechada sem a ref continua. Teste: o `test_tag_forjada_no_commit_do_pr_nao_e_a_anterior` com uma tag `origin/main` no commit do PR. O mutante volta ao nome curto. Endurecimento opcional, decisão do usuário: incluir `refs/tags/origin/*` (ou toda tag fora de `v*`) na regra `creation` de um ruleset de tags.

**A5:** não muda, porque o delta não toca `:44` nem `tem_marca`.

Corpus e sondas da rodada anterior. Copiei `s3.sh` para `/tmp/claude-0/s/539871662874/scratchpad/v049-seguranca/s3m.sh` e pus origin/main na base. Os resultados são iguais aos da rodada anterior. `legit` e `legit-guarda` dão rc 0. `bump-manual` dá rc 1 ("desde v0.2.0 ... bin/x"). `bump-outra-secao`, `cabecalho-falso`, `mover`, `crlf`, `ls` e `tab` dão rc 1. `no-cabecalho` e `cirilico` dão rc 0, porque nenhum deles é a linha exata. Sem origin/main (o `s3.sh` original), `bump-manual` dá rc 2 e o `release` legítimo também falha fechado. Os testes do PR põem origin/main nos repositórios descartáveis.

CI do head 316da9a2b: 30 checks verdes, 5 pulados (os de push na develop e a cobertura informativa) e só `bateria (espera parecer)` pendente, à espera deste parecer.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: sondas em repositório descartável no scratchpad, sem rede, e leitura do ruleset pela API (só leitura). Lacuna: gitleaks e zizmor fora do PATH. O delta não toca workflow nem traz credencial.
