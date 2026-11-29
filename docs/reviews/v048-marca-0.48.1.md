---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/marca-0.48.1
commit: d430ed4d9b2814c138d46a3f6fbfa0dbc252661b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048-marca-0.48.1

Marca da 0.48.1 (E14.179), corte na `develop` em c6edfe25 (#984), PR #989 em rascunho, head 9b015044. Revisei a marca e a versão inteira desde a marca da 0.48.0 (a90a7a93, #953). Não rodei a suíte (ela roda no CI, `R-REVIEW`); rodei só os testes do arquivo que o diff toca.

- ci: d430ed4d9b2814c138d46a3f6fbfa0dbc252661b verde

## Conferido
- Itens da versão: `git log --first-parent a90a7a93..c6edfe25` lista 27 merges (#940 a #984). Cada um acrescenta exatamente um fragmento em `changelog.d/`, e os 27 fragmentos são os 27 que a marca apaga: correspondência um a um, sem sobra nem falta. #983, #985 e #986 entraram depois do corte e ficam para a 0.48.2, como o brief manda.
- CHANGELOG: a seção `[0.48.1] - 2026-11-29` (`CHANGELOG.md:7`) fica logo abaixo de `[Não publicado]` (linha 5, vazia) e acima de `[0.48.0]` (linha 40). O texto de cada um dos 27 fragmentos está na seção (`grep -F`, falta=0), no grupo do cabeçalho dele: 6 em Adicionado, 4 em Alterado, 17 em Corrigido. O diff do `CHANGELOG.md` contra c6edfe25 só acrescenta linhas (0 removidas). No head, `changelog.d/` tem só o `README.md`.
- Manifestos: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` passam de 0.48.0 para 0.48.1. É patch com itens "Adicionado", como nas 0.47.15 a 0.47.19 (versão por marca, diretriz 34).
- Ferramentas no head: `bin/forge-changelog conferir --base c6edfe25` deu "PR de release (versão mudou)", rc=0; `bin/forge-changelog conferir-release` deu "ok: changelog.d/ sem fragmentos pendentes", rc=0; `scripts/conferir-release.py --base c6edfe25` deu "versão base: 0.48.0 | versão da release: 0.48.1", rc=0; `git diff --check c6edfe25 9b015044` saiu limpo.
- Medidas da marca (`ritmo-e-corte.md`, não portão): segundo o PR, `scripts/pesos-do-ci.py` não achou "nenhuma amostra válida" e os pesos ficam iguais; `python3 -I scripts/pesos-do-ci.py --repo <origin> --conferir` deu rc=0 (pesos não velhos), então faz sentido o `tests/pesos-d4.json` ficar fora do diff. O placar (`mortos=60 sobreviveu=0, specs=9, falhas=1`) é medida do autor e vai ao Jarvis; não o rerrodei.
- Testes do arquivo tocado: `python3 -m unittest tests.test_changelog` rodou 100 testes, OK.
- Um commit só, em Conventional Commits em português, e o diff tem só os 30 arquivos da marca (`R-FLUXO`; nada contra `R-VERIFY`).
- CI do head 9b015044 (`gh pr checks 989`): suíte 1/5 a 5/5, teto de pulados, bateria (passos, python 3.14, verificações longas), instalação, árvore já provada e bateria (pareceres) estão todos verdes. `catraca` e `catraca (conferência)` estão vermelhos só no passo "Texto do PR": faltam `## Projeto de origem` e `## Como medir` (`R-CONTRIB`). O passo de código ("Regras que somem ou afrouxam, testes que somem, custo") passou. O corpo do PR é do Jarvis (decisão do dono de 28/11 11:47, B), e o job roda de novo com o evento `edited`, sem commit novo.

## Parecer
Aprovado no head 9b015044. A marca junta os 27 fragmentos da versão sem perder nem acrescentar nada, e os dois manifestos batem com a seção do CHANGELOG.

Para o merge: o Jarvis preenche o corpo do PR #989 (`Projeto de origem`, `Como medir`) até a `catraca (conferência)` ficar verde. A `develop` já andou depois do corte (#983, #985 e #986, cada um com fragmento). Quando a base entrar, esses fragmentos voltam a `changelog.d/` com a versão já em 0.48.1 e ficam pendentes para a 0.48.2. A ferramenta decide se a promoção os aceita, e o head novo volta a este parecer por delta.

## Revalidação (E14.200, head 78bc9200)
Delta lido: `forge-check parecer delta docs/reviews/v048-marca-0.48.1.md`, intervalo 9b015044..78bc9200, sem o que veio da base. No domínio só `CHANGELOG.md`, com +3 linhas e nenhuma removida.
- Base: 51850bed junta a `develop` em 9aace7c8 (o head atual da `origin/develop`, com #985, #986 e #983). O `git show --cc` do merge sai vazio, então não houve resolução de conflito.
- Anexo (`bin/forge-changelog release --anexar 0.48.1`, 78bc9200): as 3 linhas novas ficam no fim de `### Corrigido` da `[0.48.1]` (`CHANGELOG.md:39-41`). São o texto exato dos fragmentos `v048-changelog-data-ascii-limpa`, `v048-fechar-forge-check-da-arvore` e `v048-mutante-conferir-limpa` em 51850bed, os três do grupo Corrigido. O mesmo commit apaga os três, e `changelog.d/` fica só com o `README.md`. Os manifestos não mudam no delta (0.48.1). `git diff --check` saiu limpo.
- Ferramentas no head: `bin/forge-changelog conferir-release` deu "ok: changelog.d/ sem fragmentos pendentes", rc=0; `scripts/conferir-release.py --base 9aace7c8` deu "versão base: 0.48.0 | versão da release: 0.48.1", rc=0; `python3 -m unittest tests.test_changelog` deu OK.
- Versão: `git log --first-parent a90a7a93..9aace7c8` tem 30 itens. #983, #985 e #986 não têm rótulo.
- CI do head (`gh pr checks 989`, run 46215159564, headSha 78bc9200, success): está tudo verde, inclusive `catraca (conferência)`, que agora tem o corpo do PR.

Aprovado no head 78bc9200. O parecer anterior falava em fragmentos para a 0.48.2; isso caiu com a decisão técnica do Jarvis de anexá-los à 0.48.1.

## Revalidação (E14.214, head d430ed4d)
Delta lido: `forge-check parecer delta docs/reviews/v048-marca-0.48.1.md`, intervalo 78bc9200..d430ed4d, sem o que veio da base. No domínio só `CHANGELOG.md`, com +1 linha e nenhuma removida.
- Base: 0bd846f5 junta a `develop` em 5e366f60 (#987; é a `origin/develop` atual e o Base-sha do brief). O `git show --cc` do merge sai vazio, então não houve resolução de conflito.
- Anexo (`bin/forge-changelog release --anexar 0.48.1`, d430ed4d): a linha nova fica no fim de `### Adicionado` da `[0.48.1]` (`CHANGELOG.md:15`). É o texto exato do fragmento `changelog.d/v048-abrir-pr.md` em 0bd846f5, que é do grupo Adicionado. O mesmo commit apaga o fragmento, e `changelog.d/` fica só com o `README.md`. Os dois manifestos seguem em 0.48.1. `git diff --check 0bd846f5 d430ed4d` saiu limpo.
- Ferramentas no head: `bin/forge-changelog conferir-release` deu "ok: changelog.d/ sem fragmentos pendentes", rc=0; `scripts/conferir-release.py --base 5e366f60` deu "versão base: 0.48.0 | versão da release: 0.48.1", rc=0; `python3 -m unittest tests.test_changelog` deu OK.
- Versão: `git log --first-parent a90a7a93..5e366f60` tem 31 itens.
- CI do head (`gh pr checks 989`, run 46219235469, headSha d430ed4d, success): está tudo verde, inclusive `catraca` e `catraca (conferência)`.

Aprovado no head d430ed4d.
