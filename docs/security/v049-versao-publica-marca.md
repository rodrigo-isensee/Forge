---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-publica-marca
commit: 1dbe5d49cd6dbee354dd4caf1b2146703823e964
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049, PR 1652 (marca `sem-guarda/vX.Y.Z` no `release.yml`, ADR 0021)

Gatilhos: pipeline de release (workflow com `contents: write`), controle que dispensa a guarda de versão nos projetos.

Lido: o diff `b673bde27..1dbe5d49c` (`.github/workflows/release.yml:74-82`, ADR 0021, `tests/test_ci_workflow.py:739-783`, os dois JSON de mutantes) e, fora do diff, `bin/forge-changelog` (`guarda_tocada`, `tag_anterior`, `sem_guarda_cabe`) e o modelo `docs/security/ameacas/v049-versao-patch-v2.md` (V1.1a, V1.1g, V1.1h).

Conferido e sem achado:
- V1.1a (primeira linha exata): `release.yml:76-77` compara byte a byte a primeira linha não vazia; a sonda S2 rodou o passo extraído com `gh` e `git` fingidos contra as entradas (a) a (e) do modelo, mais CRLF: só a forma exata cria a ref.
- V1.1g (injeção e força): nenhum `${{ }}` no `run`; a versão fica no shell e é validada (`:78`) antes de virar ref; `anterior` passa pela mesma regex (`:79`) e o `git diff` usa `--no-renames` e `--end-of-options` (`bin/forge-changelog:227`); só `POST`, sem `PATCH` nem força (`:82`); nada roda depois do `exit 0` de tag existente (`:65-66`).
- `sem-guarda-cabe` falha fechada: rc 1 (toca guarda) e rc 2 (git ilegível) caem no `exit 0` sem marca (S2, casos `toca_guarda` e `erro2`).
- `permissions`: o job segue só com `contents: write`, que basta para `POST .../git/refs`; o workflow continua `permissions: {}`.
- A conferência roda com o `bin/forge-changelog` da própria árvore liberada; é a mesma confiança do `release.yml` lido dessa árvore (quem muda um muda o outro, pelo mesmo PR do dono), sem superfície nova.

## Achados
- A1 (bloqueante) .github/workflows/release.yml:76 · marca sem-guarda/vX.Y.Z já existente (criada antes por quem tem escrita) não deixa o job vermelho: release de guarda sai rc 0 e a marca forjada fica; V1.1g e ADR 0021 item 4 pedem vermelho. Ver S1.
- A2 (recomendado) .github/workflows/release.yml:79 · a tag anterior é a maior v* mesclada, sem filtro menor que a versão (tag_anterior faz o filtro); uma v* forjada acima da atual, num commit recente, encolhe o diff medido. Ver S3.
- A3 (recomendado) .github/workflows/release.yml:82 · não explorável: só com escrita de tag na janela entre checkout e gh release create (V1.1h); se a tag vX já existir no remoto, a release fica nela e a marca vai a GITHUB_SHA, noutro sha.
- A4 (recomendado) tests/test_ci_workflow.py:739 · os testes da marca só leem o texto do passo; o modelo (V1.1a, V1.1g) pede o passo extraído rodando com gh fingido contra (a) a (e) e contra marca já existente, como a sonda S2.

## Sondas
- S1 · sonda.sh, git fingido com refs/tags/sem-guarda/v0.51.0 existente, notas com Guarda: não e sem-guarda-cabe rc 1 · espera: rc != 0 (job vermelho) · obtido: rc=0 POST=0 (job verde, marca prévia intacta)
- S2 · sonda.sh, passo :63-82 com gh e git fingidos contra exata, (a) a (e), CRLF, cabe rc 1 e rc 2 · espera: POST só na exata com rc 0 · obtido: exata POST=1; os outros nove POST=0
- S3 · printf 'v0.50.4\nv0.99.0\n' pelo pipeline de :79 com tag=v0.51.0 · espera: v0.50.4 · obtido: v0.99.0

## Detalhe dos achados
**A1 (alta).** Evidência: `release.yml:76-81` só consulta a marca no `POST` final (`:82`); os quatro `exit 0` anteriores (`:77`, `:78`, `:80`, `:81`) saem verdes sem olhar `refs/tags/sem-guarda/$tag`. Caminho: Q3 do modelo (quem tem escrita de tag, inclusive um agente com o token de escrita) cria `sem-guarda/v0.51.0` antes da release; a release v0.51.0 toca `hooks/`; o job sai verde e o projeto lê a marca e dispensa a guarda. A V1.1g separou esse caso da V1.1h justamente para ele ficar visível. Correção mínima: logo depois do `gh release create` (`:73`), antes de `primeira=`, recusar com `exit 1` quando `git rev-parse -q --verify "refs/tags/sem-guarda/$tag"` acha a ref (o checkout tem `fetch-depth: 0` e traz as tags), com mensagem que nomeia a ref; o `POST` segue cobrindo a corrida. Teste: o do A4, caso "marca já existe" com notas sem a linha, com cabe rc 1 e com a forma exata. Esforço P. Dono: `devops-engineer` (workflow; envia o dono, o bot não tem o escopo `workflow`).

**A2 (média).** Evidência: `release.yml:79` usa `sort -V | tail -n 1` sem comparar com `$versao`; `bin/forge-changelog:231-238` (`tag_anterior`) filtra `t < versao`. Caminho: quem tem escrita põe `v0.99.0` num commit da develop posterior ao toque em `bin/`; esse commit entra em `$GITHUB_SHA`; o diff medido começa nele e a release de guarda passa no `sem-guarda-cabe`. Hoje a V1.1h (aceita) já dá o mesmo a esse atacante; quando a regra de tag do dono cobrir só `sem-guarda/*`, este caminho continua aberto. Correção mínima: no pipeline de `:79`, ficar só com as tags de versão menor que `$versao` (por exemplo `printf '%s\n' "$tag"` junto na lista, `sort -V` e pegar a linha anterior à de `$tag`), e uma frase na ADR 0021 item 5: a regra de tag do dono cobre `v*` e `sem-guarda/*`, porque o `v*` limita o diff. Esforço P. Dono: `devops-engineer` (workflow) e o autor da ADR.

**A3 (baixa).** A ADR 0021 item 1 promete a marca no mesmo sha da tag. Correção mínima: depois do `gh release create`, comparar `gh api "repos/$GITHUB_REPOSITORY/git/ref/tags/$tag" --jq .object.sha` com `$GITHUB_SHA` e sair sem marca quando diferem; ou o leitor da marca (`bin/forge_versoes.py`, PR seguinte) exigir o mesmo sha. Esforço P. Dono: `devops-engineer`.

**A4 (baixa).** O caso de abuso V1.1a e o V1.1g listam o teste executável; os testes de `:739-783` e os mutantes provam a forma do texto, não o comportamento. A sonda `sonda.sh` deste parecer serve de base. Esforço P. Dono: `qa-engineer`.

Fora dos achados: a V1.1g pede a regex da versão "antes de tudo"; ela vem depois do `gh release create` (`:78`). Para a marca não muda nada (a ref só se monta depois da regex), e a tag e a release com versão torta são comportamento anterior a este PR.

## Riscos aceitos e ferramentas
V1.1h (marca criada à mão por quem tem escrita) segue risco aceito na ADR 0021 item 5 e no modelo, até a regra de tag do dono; o A1 não a reabre, só exige que a marca prévia apareça. O A2 pede que essa regra cubra também `v*`.

Ferramentas: o verificador de shell sobre o `run` extraído (`:63-82`), rc 0. Faltaram no ambiente `actionlint`, `zizmor` e `gitleaks` (lacuna; não instalados, `R-CUSTO`). CI do head `1dbe5d49c` lido em 2026-12-22: as partes da suíte ainda pendentes, o resto verde; o parecer reprovado não depende disso.
