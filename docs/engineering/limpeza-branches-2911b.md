# Limpeza 2 de branches (29/11)

Pedido v048, etapa E14.308 (tech-lead). Autorização: DECISÃO DO DONO de 29/11 ~07:30 no Histórico do v048 ("pode apagar as 21 que podem ser apagadas"), sobre a lista "Apagar (21)" da triagem E14.307 (`docs/melhoria/triagem-branches-2911.md`, branch `melhoria/v048-triagem-branches-velhas`). Complementa a limpeza 1 (`docs/engineering/limpeza-branches-2911.md`, E14.297).

## Como foi feito (`medido`)
- Antes: `git ls-remote origin 'refs/heads/*'` = 64 branches no GitHub.
- Para cada branch, logo antes de apagar: `git ls-remote origin refs/heads/<branch>` conferido contra o prefixo da coluna Head da triagem; só com o head igual, `git push origin --delete <branch>`, uma por vez, sem `--force`.
- Depois: `git ls-remote origin 'refs/heads/*'` = 43 branches; nenhuma das 21 aparece.
- Cópias: `forge-copia limpar <cópia>` em cada cópia de `~/.forge-contrib/wt` e `~/.forge-contrib/.forge/wt` cuja branch atual é uma das 21; a ferramenta só apaga a cópia limpa, com tudo na origem e o item acabado.

## Branches apagadas (21 de 21; nenhum head tinha mudado)

| Branch | Head conferido |
|---|---|
| `melhoria/forge-pesado-m12` | `bfbd2592a8fe` |
| `melhoria/marca-0.47.19` | `cfc7bd6dbe4e` |
| `melhoria/v0457-e3cfg` | `ca41aab31b97` |
| `melhoria/v047-h4-atualiza-branch` | `5dcab8df9c82` |
| `melhoria/v0476-mp2-mp4` | `5895657f4b75` |
| `melhoria/v0479-conformidade-sessao-forge` | `2b3aa8ccda2a` |
| `melhoria/v0480-placar-prometido` | `d315213e267f` |
| `melhoria/v0480-vigia-trava-critica` | `c7c40a5f66b5` |
| `melhoria/v0481-devcontainer-sem-gh` | `9f1aa3d5f5bc` |
| `melhoria/v0481-hook-raiz-forge` | `444a601aa8ed` |
| `melhoria/r-teto-suite-morta` | `f5f153e1e5c8` |
| `melhoria/v047-teste-teto-carga` | `d79004695679` |
| `melhoria/v0479-comando-pronto-resto` | `69b2c4e2c2f0` |
| `melhoria/v0480-prepush-envio-local` | `ff3e81da35fe` |
| `melhoria/v0475-ruleset-tags` | `cfc83c6733b3` |
| `melhoria/v0480-ruleset-develop` | `e608f35e13c9` |
| `melhoria/v047-jargao-id-duas-letras` | `49ba5d526252` |
| `melhoria/v048-changelog-data-ascii` | `52ade93a16d0` |
| `melhoria/v048-mutante-conferir-spec-de-teste` | `6914365c8cc9` |
| `melhoria/v048-vermelho-pacote` | `da8d0a416588` |
| `promocao/0.47.2` | `4068c807136b` |

## Cópias locais
- 47 cópias estavam numa das 21 branches; 43 apagadas pelo `forge-copia limpar` (9 de `v0481-devcontainer-sem-gh`, 22 de `v0481-hook-raiz-forge`, 4 de `marca-0.47.19`, 4 de `v047-jargao-id-duas-letras`, 4 de `v048-vermelho-pacote`).
- Ficaram 4, recusadas pela ferramenta (nada contornado):

| Cópia | Motivo dado pelo `forge-copia limpar` |
|---|---|
| `~/.forge-contrib/wt/v0480-prepush-envio-local` | sem PR fechado e sem `vazio: sim` (branch sem PR) |
| `~/.forge-contrib/wt/v0480-ruleset-develop` | commit fora da origem (134 commits em outras refs locais do clone) |
| `~/.forge-contrib/.forge/wt/v048-changelog-data-ascii-tech-lead` | sem PR fechado e sem `vazio: sim` (branch sem PR) |
| `~/.forge-contrib/.forge/wt/v048-mutante-conferir-spec-de-teste-qa-engineer` | sem PR fechado e sem `vazio: sim` (branch sem PR) |

As 3 de branch sem PR só saem pelo dono ou à mão: o `forge-copia limpar` não tem caso para "branch apagada por decisão do dono".

## Contagem final
- Apagadas no GitHub: 21. Ficaram por head mudado: 0.
- Sobraram no GitHub: 43 branches (`git ls-remote origin 'refs/heads/*'`, depois da limpeza), mais esta branch do relatório.
- Nenhuma outra branch foi tocada.
