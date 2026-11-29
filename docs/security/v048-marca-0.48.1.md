---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/marca-0.48.1
commit: 78bc920077189e83976029d726aa328073855636
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: volta da marca da 0.48.1 (#989), só o delta até 78bc9200 (v048 E14.202)

Gatilhos: nenhum no delta. É o merge da develop e o changelog anexado. A rodada anterior (E14.181, em 9b015044, `aprovado`) fica no git e segue valendo para o que não mudou.

## Delta lido
- **`forge-check parecer delta`:** o intervalo é `9b015044..78bc9200`, sem o que veio da base. Fora do domínio só ficou `CHANGELOG.md`. A ferramenta diz "nenhum arquivo do domínio mudou".
- **Merge `51850bed` (develop `9aace7c8`, que traz #983, #985 e #986):** `git diff-tree --cc` sai vazio, então não houve resolução manual de conflito. Comparei `9aace7c8..78bc9200` sem `docs/`, `CHANGELOG.md`, `changelog.d/` e os dois `plugin.json`: o diff é vazio. O código, os hooks, os testes e os workflows da branch são idênticos aos da develop. Os três PRs foram mesclados com parecer de segurança próprio `aprovado` (`v048-changelog-data-ascii-limpa`, `v048-fechar-forge-check-da-arvore`, `v048-mutante-conferir-limpa`). Nenhum dos três tem rótulo, o que confirma que nenhum afrouxa regra. A lista de PRs com regra afrouxada na versão fica a mesma da rodada anterior (dez).
- **Anexo `78bc9200`:** o commit toca 4 arquivos. São `CHANGELOG.md` (+3, cada linha na sua subseção dentro de `[0.48.1]`) e a remoção dos 3 fragmentos, cujo texto foi conferido palavra por palavra contra `9aace7c8:changelog.d/`. Reproduzi o anexo numa worktree temporária em `51850bed`: `bin/forge-changelog release --anexar 0.48.1` gera uma árvore cujo `git diff --cached 78bc9200` é vazio, e `conferir-release` responde `ok: changelog.d/ sem fragmentos pendentes`. A versão segue `0.48.1` nos dois `plugin.json`, sem subir. Não achei padrão de segredo nas linhas acrescentadas.

## CI do head 78bc9200
- ci: 78bc920077189e83976029d726aa328073855636 verde

No run 46215159564 (`success`, headSha 78bc9200) passaram as suítes 1/5 a 5/5, o teto de pulados, as baterias (incluindo pareceres), a instalação e "árvore já provada". No run 46215159664 (`success`) passaram a catraca e a catraca (conferência).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Não estão no PATH: `gitleaks`, `osv-scanner`, `semgrep`, `zizmor`, `actionlint` e `trivy`. É lacuna registrada, e o delta não toca workflow nem dependência.
