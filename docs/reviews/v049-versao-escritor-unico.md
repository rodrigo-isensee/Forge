---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: f16b22c6033d8eff6016b93f355f5984300175ce
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (PR 1646, PR-1c1: escritor único da marca `Guarda: não` no `bin/forge-changelog`)

Etapa E1.3249, revalidação depois da volta 1. Primeira rodada no head `c36abd1` (aprovado); esta no head `f16b22c`.

## Achados
- A1 (recomendado) bin/forge-changelog:226 · `conferir_sem_guarda` mede só `tag..HEAD`: com `hooks/h.py` alterado e não commitado, `release 0.2.0 ... --sem-guarda` deu rc=0 e gravou a marca. A publicação re-checa no `GITHUB_SHA` (desenho §2 item 4, PR-1c2); recusar árvore suja em caminho de guarda fecha o furo local.
- A2 (recomendado) bin/forge-changelog:41 · o comentário cita `normalizar_marca`, mas a função se chama `tem_marca`; alinhe o nome.

## Revalidação
Delta lido: `forge-check parecer delta docs/reviews/v049-versao-escritor-unico.md`, intervalo `c36abd1..f16b22c` (revalida: sim; `bin/forge-changelog` +47/-6, `tests/test_changelog_guarda.py`, `tests/mutantes/v049-versao-escritor-unico{,-3,-4,-5}.json`). O resto não foi relido.

- `conferir`: `marcas_por_secao` conta as linhas com a marca por (cabeçalho, linha, logo depois do cabeçalho), e a diferença de `Counter` entre a base e o HEAD dá só as novas; a nova só passa no PR de release (versão mudou), na grafia exata, logo depois do `## [<versão do PR>]`. Linha da base movida ou duplicada conta como nova e reprova: falha fechada. Base sem `CHANGELOG.md` vira texto vazio (a base ilegível já sai antes, na leitura da versão).
- `release --anexar`: entrada com a marca refaz `conferir_sem_guarda` antes de gravar, com a mensagem do chamador; o teste confere que a entrada e o fragmento ficam intactos na recusa.
- `tem_marca`: NFKC, descarte de caracteres `Cf` e regex sem caixa; vale em fragmento, `[Não publicado]` e no `CHANGELOG.md` inteiro.
- Testes: 8 novos, cada um num ramo de falha ou no caminho legítimo; o teste de `[Não publicado]` agora põe a linha na base, provando que a leitura é da seção inteira. Rodei `tests.test_changelog_guarda`: 25 OK.
- Mutantes: um por linha de guarda mudada, em `tests/mutantes/v049-versao-escritor-unico-3.json`, `-4.json` e `-5.json`, e o de `tests/mutantes/v049-versao-escritor-unico.json` realinhado à fonte; os jobs de mutação do CI de cada spec estão verdes, sem refazer.
- Tamanho: o item soma cerca de 110 linhas de código, dentro do teto H1; um comportamento (a marca só sai do `release --sem-guarda`).
- Commits: Conventional Commits em português, um `fix` e um `test`.
- Segurança: parecer próprio do `security-engineer`; não refeito aqui.
- A1 e A2 não devolvem (`R-REVIEW`): sem defeito provado no comportamento.

## Parecer
Aprovado.

- ci: f16b22c6033d8eff6016b93f355f5984300175ce verde
`gh pr checks 1646` no head: suíte 10/10 (a parte 4/10 rodada de novo por teste instável alheio), instalação, mutação de cada spec, catraca, bateria e teto de pulados verdes.
