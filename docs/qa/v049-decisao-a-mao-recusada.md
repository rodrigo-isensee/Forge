---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: 5a5fffa3be0dd8255d3fb8eea20225e5de189501
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049 DECISAO-A-MAO-RECUSADA-NA-HORA (E1.2925, revalidação do PR 1579, volta E1.2892)

Controle da fábrica (`hooks/conformidade.py`), `R-QA`. afrouxamento real: não. O delta desde o último parecer (`fd516a36`) não mexe em guarda: os commits novos são pareceres das três revisões e o merge da develop, e o único código do domínio vindo da branch é a resolução do conflito em `bin/forge-testes` (duas entradas do `test_decisao_a_mao_recusada`, nas tuplas `FORGE_CHECK` e `RODAM_OS_HOOKS`). Nenhuma regra sai nem enfraquece.

- ci: 5a5fffa3be0dd8255d3fb8eea20225e5de189501 verde

`gh pr checks 1579` no head `5a5fffa3` (igual ao remoto): suíte 3.12 partes 1 a 10, `bateria (pareceres)`, passos, verificações longas, python 3.14, instalação, teto de pulados, catraca (conferência), as 9 specs de mutação do diff e a lista das specs, todos `pass`.

## O que mudou
`forge-check parecer delta docs/qa/v049-decisao-a-mao-recusada.md` (intervalo `fd516a36..5a5fffa3`, sem o que veio da base) lista no domínio: `bin/forge-testes` e `tests/test_testes_tocados.py`, ambos do merge da develop (E1.2920). Conferi a resolução do conflito: `forge-testes` do head menos `forge-testes` da base `685b1958` dá só `test_decisao_a_mao_recusada` na `FORGE_CHECK` e na `RODAM_OS_HOOKS` (as duas entradas da branch), mais o mapa de `bin/forge_dono.py`, que a branch já trazia; as entradas novas da develop (`test_jarvis_forge_gh_token`, `test_hist_parecer_sha_nao_commit`, `test_forge_copia_worktree_link`, `test_pareceres_status_replay`) seguem todas presentes. `hooks/conformidade.py` e os testes da regra não mudaram desde o parecer anterior.

## Delta → teste → resultado
| Item | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Merge: o módulo da regra roda onde os hooks rodam (tuplas do `forge-testes`) | `tests.test_testes_tocados` (o mapa de testes afetados) | módulo de teste da regra ausente da tupla | passou |
| Regra de recusa da decisão a mão (inalterada desde `fd516a36`) | `tests.test_decisao_a_mao_recusada` (17 testes) | escrita sem a frase, link simbólico e duro | passou |

## Vermelho antes do verde e mutantes
Sem teste novo nem guarda mudada no delta: vermelho e mutação do parecer anterior (`fd516a36`: 1 teste prova a regra nova e 16 não provam por herdarem guarda anterior; mutantes da guarda todos mortos) seguem valendo, pois `hooks/conformidade.py` e as specs são os mesmos. A linha de tupla do `forge-testes` não é condição de guarda; sem mutante a declarar.

## Testes
`python3 -m unittest tests.test_decisao_a_mao_recusada tests.test_testes_tocados` no `5a5fffa3`: 263 testes em 133 s, OK (skipped=1, pulo antigo do `test_testes_tocados`, fora do diff). A suíte inteira é a do CI no mesmo sha.

## Janela de carga
Rodada curta de unidade, não é E2E; `cpu.pressure` indisponível no sandbox.
