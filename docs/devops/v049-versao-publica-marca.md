---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-versao-publica-marca
commit: 1dbe5d49cd6dbee354dd4caf1b2146703823e964
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-22
---
# Parecer de devops: v049, o release.yml cria a ref `sem-guarda/vX.Y.Z` (PR 1652)

Gatilho: toca `.github/workflows/release.yml` (workflow que publica release; classe C). Escopo: diff `b673bde2..1dbe5d49` em `.github/workflows/release.yml` (+9 linhas no passo "Tag e release"), a ADR 0021 e os testes. `permissions`, `needs` e `timeout-minutes` do job `release` não mudaram.

- ci: 1dbe5d49cd6dbee354dd4caf1b2146703823e964 verde

## Achados
- A1 (recomendado) .github/workflows/release.yml:66 · Rerun após falha do POST nunca cria a marca: a tag já existe (`gh release create` a criou), o passo sai em `exit 0` "já existe" e o job fica verde sem marca. Falha para o lado seguro (trava a sessão), mas em silêncio.

## Conferência
- Ordem: `gh release create` (sob `bash -e`, rc diferente de 0 derruba o job) vem antes de tudo o que é novo. O `exit 0` de tag existente (linha 66) fica antes e nada do bloco novo roda nele. Os quatro `exit 0` novos ("sem marca: ...") são os últimos comandos do ramo e nada vem depois deles; só o POST fecha o fluxo. Condições na ordem barata para cara: primeira linha de `notas.md`, formato da versão, tag anterior, `sem-guarda-cabe`.
- Falha fechada: qualquer dúvida deixa a release sem marca (a sessão do cliente trava, o caminho conservador). `sem-guarda-cabe` com rc 1 (toca guarda) ou rc 2 (erro) cai no mesmo `|| { ...; exit 0; }`, o que é o desejado aqui. `git tag --list --merged` termina em `|| true`, e sem tag anterior não há marca.
- Idempotência e rerun: com o job inteiro refeito antes da release existir, o fluxo é o normal. Com a release criada, o rerun cai no `exit 0` (A1). O POST é sem força (`POST`, nunca `PATCH`), então uma marca que já existe dá 422 e o job fica vermelho, como diz a ADR; não há como reescrever a marca nem apontá-la para outro sha. A ref aponta o mesmo `GITHUB_SHA` da tag.
- Falha de rede no POST: o job fica vermelho (`-e`) depois de a release já estar publicada. A tag e a release ficam íntegras, só a marca falta. Reexecutar o job não conserta (A1); o conserto é criar a ref à mão, com autorização do dono, ou ampliar o ramo "já existe". A suíte (`needs: testes`) não é afetada.
- Permissões: `contents: write` já era do job e basta para `POST git/refs` com `github.token`; nenhum escopo novo, nenhum segredo novo, `permissions: {}` no topo mantido. Criar ref com `GITHUB_TOKEN` não dispara outro workflow. O `checkout` segue com `persist-credentials: false`; o token só entra como `GH_TOKEN` neste passo.
- Injeção: o `run` não interpola contexto `${{ }}`; `$versao`, `$tag`, `$anterior` e `$GITHUB_SHA` ficam no shell, entre aspas; `versao` passa pelo regex antes de entrar no nome da ref (o `gh release create` com `$tag` já existia antes). O `[[ =~ ]]` é bash e o passo roda em bash (padrão do runner).
- `R-MAIN`: o workflow roda no push do dono na `main`, não escreve nela, só acrescenta uma ref de tag depois da release. `R-CUSTO`: um `gh api` e um `python3` locais, grátis; o diff não mexe na duração do job (timeout de 5 min folgado). `R-VERIFY`: sem `continue-on-error`, `[skip ci]`, teste pulado ou check desligado; os `exit 0` são de decisão e são cobertos por teste e mutantes. `R-CONFORMIDADE`: não altera proteção, ruleset nem segredo; uma regra de tag do dono sobre `sem-guarda/*` faria o POST falhar de forma visível, não calada.
- Ação por SHA, nenhuma ação nova.

## Provas
- Ferramentas: `shellcheck -s bash` no `run` extraído do passo: limpo. YAML lido pelo Python sem erro. `actionlint` e `zizmor` ausentes nesta estação: achado de ferramenta ausente (`scripts/preparar-estacao.sh`), não bloqueia este diff; o CI do head cobre o resto.
- `gh pr checks 1652` no head `1dbe5d49`: todos concluídos e verdes, suíte em 10 partes, mutação (specs do diff) das duas specs, instalação, teto de pulados e `catraca (conferência)`; pulados só os jobs de push na `develop`. Fora do critério: `bateria (espera parecer)` e `catraca (espera rótulo)`.
- Não rodei suíte nem mutante: o CI do head cobre.
