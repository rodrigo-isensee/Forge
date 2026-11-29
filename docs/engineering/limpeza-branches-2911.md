# Limpeza de branches do GitHub (29/11)

Pedido v048, etapa E14.297, ordem do dono de 29/11: apagar no GitHub as branches de PR já mesclado.
Critério do brief: apagar só se o head da branch for o `headRefOid` do PR mesclado ou estiver na história da `develop`; branch com commit depois do merge fica.

## Contagem
- Branches no GitHub antes: 71 (68 fora de `main`, `develop` e `homolog`).
- Candidatas do levantamento: 18. Apagadas: 7. Ficaram: 11.
- Branches no GitHub depois: 64 (61 fora de `main`, `develop` e `homolog`).

## Apagadas (head igual ao head do PR mesclado)
| Branch | PR | Head |
|---|---|---|
| melhoria/v0480-bp13-desenho | #838 | 84a1f3afb814a6a0799011dfb44dc75047a034d0 |
| melhoria/v0480-bp-desenhos | #830 | a89d8c99d93b511a8a83ef862e7ddc57c80189e2 |
| melhoria/v0480-d6c-idioma-ordens | #866 | 7247f3e2fbee4c8d1086a04fbbf71def5979b2ee |
| melhoria/v0481-prazo-forge | #888 | 1d085aaa660aaffdecee19e52e68e6c1471d4c3b |
| promocao/0.47.4 | #641 | 837005580fd9ba8221c738e9c86badb0a91a73ce |
| promocao/0.47.11 | #710 | 27219fe5cb79e171776b5d05d0cffde1bcc11244 |
| promocao/0.47.13 | #751 | 821db42ed97e83e2108e1b88cace186eed89da6a |

Cada uma com `git ls-remote` conferido logo antes de `git push origin --delete <branch>`, uma por vez, sem `--force`.

## Ficaram (head diferente do PR mesclado e fora da história da `develop`)
| Branch | PR mesclado (head) | Head atual | Motivo |
|---|---|---|---|
| melhoria/forge-pesado-m12 | #499 (032e599c) | bfbd2592 | 1 commit depois do head do PR |
| melhoria/marca-0.47.19 | #905 (9487d956) | cfc7bd6d | 3 commits depois do head do PR |
| melhoria/v047-h4-atualiza-branch | #633 (78170196) | 5dcab8df | história reescrita: o head do PR não está na branch |
| melhoria/v0457-e3cfg | #531 (df242407) | ca41aab3 | história reescrita: o head do PR não está na branch |
| melhoria/v0476-mp2-mp4 | #655 (6889c028) | 5895657f | 1 commit depois do head do PR |
| melhoria/v0479-conformidade-sessao-forge | #742 (c14b1a14) | 2b3aa8cc | história reescrita: o head do PR não está na branch |
| melhoria/v0480-placar-prometido | #798 (abe1d0be) | d315213e | história reescrita: o head do PR não está na branch |
| melhoria/v0480-vigia-trava-critica | #853 (a419a540) | c7c40a5f | história reescrita: o head do PR não está na branch |
| melhoria/v0481-devcontainer-sem-gh | #926 (47e4a197) | 9f1aa3d5 | 1 commit depois do head do PR |
| melhoria/v0481-g3-parte2 | #927 (6d89d684) | 41d7c3aa | 2 commits depois do head do PR |
| melhoria/v0481-hook-raiz-forge | #930 (8abb84e2) | 444a601a | 2 commits depois do head do PR |

Decidir o destino delas (abrir PR do que sobrou ou apagar) é do dono.

## Cópias de trabalho (`~/.forge-contrib/wt`; `~/.forge-contrib/.forge/wt` sem nenhuma)
Só as branches apagadas têm cópias: `v0480-d6c-idioma-ordens` e `v0481-prazo-forge`. Removidas com `forge-copia limpar`.
- Apagadas (4): `v0480-d6c-idioma-ordens`, `v0481-prazo-forge`, `v0481-prazo-forge-qa-engineer`, `v0481-prazo-forge-security-engineer`.
- Ficaram (5):
  - `v0481-prazo-forge-sec`: tem arquivos não rastreados (`catraca.py`, `neutralidade.py`).
  - `v0481-prazo-forge-qa`, `-rev`, `-tech-lead`, `-tech-lead-2`: o `forge-copia limpar` recusou ("commit fora da origem"). O head de cada uma está na história do head do PR #888 (`refs/pull/888/head`), mas a ferramenta não conta essa ref e a recusa não foi contornada.
- `v0481-prazo-forge-d2`: HEAD destacado (sem branch), fora do escopo; ficou.
