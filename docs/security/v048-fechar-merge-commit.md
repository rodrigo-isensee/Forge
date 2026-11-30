---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-merge-commit
commit: f8f451eb5b30d8ce50af5be59a4ae800b9ed4438
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.395, PR #1014, 1ª rodada)

Gatilhos: controle do fluxo de integração (merge preso ao head conferido), R-FLUXO, R-REVIEW.

Escopo lido: o diff `1d11afba..f8f451eb` (13 arquivos): `bin/forge-fechar` (método da develop `--squash` para `--merge`, comentários), `tests/test_forge_fechar.py` (classe `MergeCommitNaDevelop`), `tests/mutantes/v048-fechar-merge-commit.json` (M1, M2), os 8 testes antigos que passam a esperar `--merge` e o fragmento do changelog.

- ci: f8f451eb5b30d8ce50af5be59a4ae800b9ed4438 verde

## Conferência

- O único `gh pr merge` do script segue em `mesclar_direto` (`bin/forge-fechar:1060`), com `--match-head-commit "$2"`; o passo 6 o chama com `$metodo` e `$remoto_sha` (`bin/forge-fechar:2094`), e a promoção P6 com `--merge` (`bin/forge-fechar:1536`). A tabela de bases (`bin/forge-fechar:223-227`) só tem `origin/develop` com `metodo=--merge`; `main` e qualquer outra base recusam. Nenhum caminho do fechamento junta por squash, rebase ou sem o head: `grep` por `--squash`/`--rebase` em `bin/forge-fechar` só acha comentário (linha 723, sobre limpeza de clone).
- A troca alinha o script ao hook `parecer` do #1009 (`hooks/parecer.py:385-395`, `so_merge_commit`), que recusa `--squash` e `--rebase` na develop e na homolog: antes desta mudança o próprio `forge-fechar` cairia no bloqueio. Com merge commit, o head conferido vira pai do commit de merge, então parecer e entrega apontam para commits alcançáveis da develop (motivo da nota de 29/11 na ADR 0012); a conferência pós-merge (`bin/forge-fechar:2101-2106`: MERGED, head igual ao conferido, base alvo, commit de merge presente) continua igual.
- O corpo do merge (`corpo_do_merge`, `bin/forge-fechar:1955-1963`) passa a ir como corpo do merge commit, com o mesmo conteúdo que ia ao squash (corpo do PR sem as linhas `Parecer:` mais as linhas do parecer): não amplia o que entra no histórico. O título fica o padrão do repositório ("Merge pull request #N from ..."), que o `forge-contador` e o `forge-placar` já leem.
- Testes: `MergeCommitNaDevelop` prova o comando exato do merge real (`gh pr merge melhoria/x --merge --match-head-commit <sha>`) e o anúncio do `--dry-run` sem `--squash`/`--rebase`. Mutante M2 (tirar o `--match-head-commit`) rodado à mão nesta cópia: o teste falha (morto), cópia restaurada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, `git diff`, `grep`, a stack de testes da biblioteca padrão (a classe nova e os 9 módulos do fechamento tocados, 189 testes OK localmente) e o mutante M2 à mão. `gitleaks` não foi necessário (diff sem credencial nem configuração).

Observação fora do domínio de segurança, para o `tech-lead` (sem caminho de ataque: o hook barra o método errado): `docs/fechamento-integrador.md:26` ainda descreve o passo 6 com `gh pr merge --squash --match-head-commit`, em desacordo com o código revisado e com a nota de 29/11 da ADR 0012.
