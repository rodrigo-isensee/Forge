---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: 5343647b2ccdf3774dff51b230d6e15bd21baa72
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (PR 1646, PR-1c1: escritor único da marca `Guarda: não` no `bin/forge-changelog`)

Etapa E1.3249, revalidação depois da volta 4 (E1.3274). Primeira rodada no head `c36abd1` (aprovado), volta 1 no `f16b22c`, volta 2 no `60a7ac9`, volta 3 no `316da9a` (aprovado em `9f20219`); esta no head `5343647`.

## Achados
- A1 (recomendado) bin/forge-changelog:241 · `conferir_sem_guarda` mede só `tag..HEAD`: com `hooks/h.py` alterado e não commitado, `release 0.2.0 ... --sem-guarda` deu rc=0 e gravou a marca. A publicação re-checa no `GITHUB_SHA` (desenho §2 item 4, PR-1c2); recusar árvore suja em caminho de guarda fecha o furo local.
- A2 (recomendado) bin/forge-changelog:42 · o comentário cita `normalizar_marca`, mas a função se chama `tem_marca`; alinhe o nome.

## Revalidação
Delta lido (volta 4): `forge-check parecer delta docs/reviews/v049-versao-escritor-unico.md` (revalida: sim; `bin/forge-changelog` mudou depois do parecer), commit `5343647`: `bin/forge-changelog` +6/-2, `tests/test_changelog_guarda.py` +20, `tests/mutantes/v049-versao-escritor-unico-6.json` +12/-1. O `3005fca` em cima só muda `docs/security/`, de outro portão. O resto não foi relido.

- `MAIN_REMOTA = "refs/remotes/origin/main"` (bin/forge-changelog:48), usada só em `tag_anterior` (:235): o nome por extenso fecha o furo da ordem de resolução do git (`refs/tags/` e `refs/heads/` antes de `refs/remotes/`), em que uma tag ou branch local `origin/main` no commit do PR tornava alcançável a tag forjada. Não sobra outro uso de `origin/main` abreviado no script (grep). Sem a ref, o `git` segue saindo com 2: o teste `test_sem_origin_main_falha_fechada` continua no conjunto e passa.
- Testes: 2 novos, com a tag e com a branch `origin/main` no HEAD do PR; os dois esperam rc=1 e o diff medido desde `v0.1.0`. Rodei `tests.test_changelog_guarda.ConferirMarcaNoChangelog`: 12 OK.
- Mutantes: o `forge-mutante` da `tests/mutantes/v049-versao-escritor-unico-6.json` recusou pela carga da máquina (load1/nproc no teto). Apliquei à mão o mutante novo da :48 (`MAIN_REMOTA = "origin/main"`) e rodei os 2 testes declarados: os 2 falham, então o mutante morre pela guarda certa; revertido com `git checkout`. O `de` do mutante do `--merged` bate com a linha 235 atual. No CI do head, `mutação (specs do diff)` da -6 está verde.
- Tamanho: 1 constante e 1 argumento trocado no delta; o item segue dentro do teto H1, com um comportamento só.
- Commit: um `fix(changelog)` em Conventional Commits e em português, que cita o achado A4 da segurança.
- A1 e A2 seguem como recomendados, fora do delta (A1 com a linha atualizada para :241), e não devolvem o item (`R-REVIEW`).
- Segurança: o fechamento do A4 é do `security-engineer` (aprovado em `3005fca`); não refiz o parecer dele.

## Parecer
Aprovado.

- ci: 5343647b2ccdf3774dff51b230d6e15bd21baa72 verde
Run 50941497685 do head: suíte 10/10, instalação, bateria (python 3.14, passos, verificações longas), teto de pulados e mutação de cada spec verdes; vermelhos só `bateria (pareceres)` e `bateria`, que esperam o parecer.
