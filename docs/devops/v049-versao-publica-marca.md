---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-versao-publica-marca
commit: 9d9050ca33da15b6a2b1afa50b6b293bc68b6d7d
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-22
---
# Parecer de devops: v049, o release.yml cria a ref `sem-guarda/vX.Y.Z` (PR 1652), revalidação da volta 1

Gatilho: toca `.github/workflows/release.yml` (workflow que publica release; classe C). Escopo: diff `b673bde2..9d9050ca` em `.github/workflows/release.yml` (passo "Tag e release"), a ADR 0021 e os testes. Delta desta volta (`1dbe5d49..9d9050ca`): um `exit 1` se a marca já existe e a tag anterior escolhida por `sort -V` e `awk`. `permissions`, `needs` e `timeout-minutes` do job `release` não mudaram.

- ci: 9d9050ca33da15b6a2b1afa50b6b293bc68b6d7d verde

## Achados
- A1 (recomendado) .github/workflows/release.yml:66 · Rerun após falha do POST nunca cria a marca: a tag já existe, o passo sai em `exit 0` "já existe" e o job fica verde sem marca. Vale também para o `exit 1` novo: o rerun o apaga. Falha para o lado seguro, mas calada. Foi para as ideias.

## Conferência
- Ordem dos passos e `bash -e`: `gh release create` (rc diferente de 0 derruba o job) vem primeiro; depois o `exit 1` da marca preexistente; só então os quatro `exit 0` de "sem marca" e, por último, o POST. O `exit 0` de tag existente (linha 66) segue antes de tudo e nada do bloco novo roda nele. O `exit 1` fica antes de qualquer `exit 0` de decisão, então a marca forjada nunca passa por um verde.
- `exit 1` e o rerun: é seguro. A release e a tag já foram criadas quando ele dispara; o rerun cai no `exit 0` "já existe" e nada publica de novo, nem cria marca, nem sobrescreve a existente (o POST é sem força). Não há laço nem efeito duplo. O custo é o do A1: o rerun deixa o job verde e o vermelho da primeira execução é o único aviso, o que a mensagem ("confira quem a criou") cobre. A checagem enxerga a marca porque o checkout tem `fetch-depth: 0` (traz as tags).
- Tag anterior por `sort -V` e `awk`: o grupo `{ git tag ...|grep; echo "$tag"; }` junta as tags `vX.Y.Z` mescladas com a atual, ordena por versão e o `awk` imprime a anterior à atual. Simulei com 0.47.16, 0.47.15, 1.0.0 e 0.9.0 contra `v0.47.17`: saiu `v0.47.16` (a v1.0.0 forjada acima não conta). Se a atual é a menor, sai linha vazia e o `[ -n "$anterior" ]` cai em "sem marca". Sem `pipefail`, um `grep` sem casamento não derruba o job (o último comando do pipe é o `awk`), e o caso vazio é tratado. A tag atual não existe no local antes da release (o `exit 0` da linha 66 a teria barrado).
- Falha fechada mantida: qualquer dúvida deixa a release sem marca. `sem-guarda-cabe` com rc 1 ou 2 cai no `|| { ...; exit 0; }`.
- Permissões: `contents: write` já era do job e basta para `POST git/refs`; nenhum escopo ou segredo novo. `persist-credentials: false` mantido.
- Injeção: o `run` não interpola `${{ }}`; `$versao`, `$tag`, `$anterior` ficam no shell, entre aspas, e a versão passa pelo regex antes de entrar no nome da ref.
- `R-MAIN`: roda no push do dono na `main`, só acrescenta uma ref de tag depois da release. `R-CUSTO`: um `gh api` e um `python3` locais; sem mudança de duração relevante (timeout de 5 min folgado). `R-VERIFY`: sem `continue-on-error`, `[skip ci]` nem teste pulado. `R-CONFORMIDADE`: sem mudança de proteção, ruleset nem segredo. Ação por SHA, nenhuma ação nova.

## Provas
- `shellcheck -s bash` no `run` extraído do passo no head `9d9050ca`: limpo (rc=0). `actionlint` e `zizmor` ausentes nesta estação: achado de ferramenta ausente (`scripts/preparar-estacao.sh`), não bloqueia este diff.
- `gh pr checks 1652` no head `9d9050ca`: todos concluídos e verdes, suíte em 10 partes, mutação das duas specs do diff, instalação, teto de pulados, `catraca (conferência)`; pulados só os jobs de push na `develop`. Fora do critério: `bateria (espera parecer)` e `catraca (espera rótulo)`.
- Não rodei suíte nem mutante: o CI do head cobre.
