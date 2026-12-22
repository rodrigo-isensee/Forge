---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: 5343647b2ccdf3774dff51b230d6e15bd21baa72
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049, PR 1646 (FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, PR-1c1), revalidação da volta 4

Etapa E1.3250, depois da volta 4 (E1.3274). A rodada anterior (aprovado em ab029ff17, commit 316da9a2b) fica no git. Delta lido por `forge-check parecer delta`: 316da9a2b..5343647b2 (commits 9f2021902, só parecer de review, e 5343647b2). No domínio, só `bin/forge-changelog`: a constante `MAIN_REMOTA = "refs/remotes/origin/main"` (`:48`) e o uso dela em `tag_anterior` (`:235`). Também lidos: `tests/test_changelog_guarda.py` (32 casos, verdes localmente; dois novos, a tag e a branch chamadas `origin/main`) e `tests/mutantes/v049-versao-escritor-unico-6.json` (mutante novo que volta ao nome curto).

## Gatilhos
Gatilhos: controle da fábrica (escritor único da marca de release), analisador de entrada (fragmento e CHANGELOG.md), CI do PR (`conferir`).

## Achados
- A4 (recomendado) bin/forge-changelog:235 · Corrigido em 5343647b2: `--merged refs/remotes/origin/main` por extenso; a tag e a branch `origin/main` não passam mais à frente do remoto (S1 e S2). Fecha.
- A5 (recomendado) bin/forge-changelog:44 · não explorável: o leitor aceita só a linha exata. A lista de dois-pontos parecidos é incompleta (U+02F8 e U+205A dão rc 0), e a entrada U+FE30 não tem efeito, porque o NFKC a leva a `..` antes da tradução.

## Sondas
- S1 · `bash /tmp/claude-0/s/539871662874/scratchpad/v049-seguranca/s5.sh tag-ambigua` (tag v0.2.9 e tag `origin/main` no commit do PR que toca bin/, versão 0.3.0 com a marca) · espera: rc 1 · obtido: rc 1 ("desde v0.2.0 a release toca caminho de guarda (bin/x)")
- S2 · `s5.sh head-ambigua` (branch local `origin/main` no commit do PR) · espera: rc 1 · obtido: rc 1
- S3 · `s5.sh tag-cheia` (tags `refs/remotes/origin/main` e `remotes/origin/main`, que viram refs/tags/...) · espera: rc 1 · obtido: rc 1
- S4 · `s5.sh head-cheia` (branches `refs/remotes/origin/main` e `remotes/origin/main`) · espera: rc 1 · obtido: rc 1
- S5 · `s5.sh ref-solta` (refs/origin/main, FETCH_HEAD e ORIG_HEAD no commit do PR) · espera: rc 1 · obtido: rc 1

## Detalhe dos achados
**A4: corrigido.** Com o nome por extenso, o git casa a regra exata antes de refs/tags/ e refs/heads/, e as homônimas não mudam a base. Controles: `tag-ambigua-ctl`, `forjada` e `ctl` dão rc 1; `tag-na-main` (v0.2.9 na ponta da main) dá rc 1 e mede desde v0.2.9; `sem-main` dá rc 2 (falha fechada, "malformed object name refs/remotes/origin/main"). O mutante novo do arquivo de mutantes, que volta ao nome curto, rodado numa cópia de `bin/` com as mesmas sondas, reabre o furo (S1 e S2 com rc 0); os dois testes novos o cobrem. `main-adulterada` continua com rc 0, mas só engana quem adultera a própria cópia: o CI busca o remoto do zero.

Desvio novo procurado, sem achado. `HEAD` (`:246`, `:465-467`) resolve pelo `.git/HEAD` antes de qualquer ref, e o git recusa a tag `HEAD` ("not a valid tag name"). `FETCH_HEAD` não é usado. A base do CI (`.github/workflows/ci.yml:624`) é o SHA de 40 dígitos de `git rev-parse HEAD^1`, que o git lê como objeto antes de nome de ref. As refs de `:121` já vão por extenso.

Corpus da rodada anterior sobre o head novo: `s3m.sh` `legit` e `legit-guarda` dão rc 0; `bump-manual`, `mover` e `crlf` dão rc 1. `s4.sh tag-forjada` e `tag-forjada-ctl`, sem origin/main, dão rc 2 (falha fechada).

**A5:** não muda, porque o delta não toca `:44` nem `tem_marca`.

CI do head 5343647b2: 30 checks verdes (suíte nas 10 partes, mutação dos 8 arquivos do diff, catraca, bateria) e 5 pulados (os de push na develop e a cobertura informativa).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: sondas em repositório descartável no scratchpad, sem rede. Lacuna: gitleaks e zizmor fora do PATH. O delta não toca workflow nem traz credencial.
