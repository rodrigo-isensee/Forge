---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: 316da9a2bf9095ccc7e3222d48d15e7914e7d5b7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (PR 1646, PR-1c1: escritor único da marca `Guarda: não` no `bin/forge-changelog`)

Etapa E1.3249, revalidação depois da volta 3 (E1.3273). Primeira rodada no head `c36abd1` (aprovado), volta 1 no `f16b22c` (aprovado), volta 2 no `60a7ac9` (aprovado em `8aadb3f`); esta no head `316da9a`.

## Achados
- A1 (recomendado) bin/forge-changelog:236 · `conferir_sem_guarda` mede só `tag..HEAD`: com `hooks/h.py` alterado e não commitado, `release 0.2.0 ... --sem-guarda` deu rc=0 e gravou a marca. A publicação re-checa no `GITHUB_SHA` (desenho §2 item 4, PR-1c2); recusar árvore suja em caminho de guarda fecha o furo local.
- A2 (recomendado) bin/forge-changelog:42 · o comentário cita `normalizar_marca`, mas a função se chama `tem_marca`; alinhe o nome.

## Revalidação
Delta lido (volta 3): `forge-check parecer delta docs/reviews/v049-versao-escritor-unico.md` (revalida: sim; `bin/forge-changelog` mudou depois do parecer), commits `a0b2e67` e `316da9a`: `bin/forge-changelog` +3/-2, `tests/test_changelog_guarda.py` +18, `tests/mutantes/v049-versao-escritor-unico-6.json` +11 (o mutante que tira o `--merged origin/main`). O parecer de segurança também mudou nesse intervalo, mas é de outro portão. O resto não foi relido.

- `tag_anterior` (bin/forge-changelog:231): `git tag --list --merged origin/main v*` fecha o A4 da segurança, em que uma tag `v` forjada num commit do PR virava a anterior e encurtava o diff medido. Sem `origin/main`, o `git()` sai com 2: falha fechada, coerente com o contrato de que rc 2 é erro. Com `origin/main` velha, a tag achada é mais antiga e o diff medido fica maior, ou seja, o erro vai para o lado estrito.
- Caso legítimo: as 98 tags `v*` do repositório são alcançáveis de `origin/main` (contei `--list` e `--list --merged origin/main`: 98 e 98). O `conferir` do CI roda com `fetch-depth: 0`, que traz `refs/remotes/origin/*`; a cópia da marca do `forge-fechar` (`copia_da_marca`) também busca `refs/remotes/origin/*`.
- Testes: 2 novos (a tag forjada no commit do PR não é a anterior, e o diff desde `v0.1.0` reprova por `bin/x`; sem `origin/main`, sai com 2 e cita a ref). O `setUp` põe `origin/main` na tag base. Nos testes dos mutantes de ordem (`t < versao`) e de forma (`re.fullmatch`) da `-2.json`, o `update-ref` depois da tag nova deixa essa tag alcançável, então quem a exclui é a guarda de ordem ou de forma, e não o `--merged`. Rodei `tests.test_changelog_guarda`: 30 OK.
- Mutantes: o `forge-mutante` recusou pela carga da máquina (load 13 em 4 núcleos). Numa cópia do head no scratchpad, apliquei à mão o `de`/`para` desses três mutantes (o do `--merged` na `-6.json`, os de ordem e de forma na `-2.json`) e rodei os testes declarados: os 4 falham (o do `--merged` pelos 2 testes novos; os outros dois cada um pelo seu), então os mutantes morrem pela guarda certa. No CI do head, os jobs `mutação (specs do diff)` da -2 e da -6 estão verdes.
- Tamanho: 3 linhas de código no delta; o item continua dentro do teto H1, com um comportamento só.
- Commits: um `fix` e um `test`, em Conventional Commits e em português, que citam a etapa e o achado.
- A1 e A2 seguem como recomendados, fora do delta, e não devolvem o item (`R-REVIEW`).
- Segurança: o fechamento do A4 é do `security-engineer`; não refiz o parecer dele.

## Parecer
Aprovado.

- ci: 316da9a2bf9095ccc7e3222d48d15e7914e7d5b7 verde
`gh pr checks 1646` no head: suíte 10/10, instalação, mutação de cada spec (inclusive a -2 e a -6), catraca, bateria e teto de pulados verdes; só `pareceres` e `bateria (espera parecer)` estão pendentes, esperando os pareceres.
