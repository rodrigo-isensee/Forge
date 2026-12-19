---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: 105e0b467b7a7c40abdd535ce0eeae82b110d0ed
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049 DECISAO-A-MAO-RECUSADA-NA-HORA (E1.2961, revalidação do PR 1579)

Controle da fábrica (`hooks/conformidade.py`), `R-QA`. afrouxamento real: não. O delta desde o parecer aprovado em `5a5fffa3` é só o merge da develop (`edd14bfe`) que resolveu o conflito em `bin/forge-testes`, mantendo as duas entradas (`test_forge_copia_limpar_worktree`, da develop, e `test_decisao_a_mao_recusada`, da branch). Nenhuma guarda muda, nenhuma regra sai nem enfraquece. `hooks/conformidade.py` e os testes da regra não mudaram desde o parecer anterior.

- ci: 105e0b467b7a7c40abdd535ce0eeae82b110d0ed verde

`gh pr checks 1579` no head `105e0b46` (igual ao remoto): suíte 3.12 partes 1 a 10, `bateria (pareceres)`, passos, verificações longas, python 3.14, instalação, teto de pulados, catraca (conferência), as 9 specs de mutação do diff e a lista das specs, todos `pass`; só `bateria (espera parecer)` pendente, que espera este parecer.

## O que mudou
`forge-check parecer delta docs/qa/v049-decisao-a-mao-recusada.md --base develop`: `revalida: sim (bin/forge-testes mudou depois do parecer)`. Conferi `git diff edd14bfe 105e0b46 -- bin/forge-testes`: restam só `test_decisao_a_mao_recusada` nas tuplas `FORGE_CHECK` e `RODAM_OS_HOOKS` e o mapa de `bin/forge_dono.py` (que a branch já trazia); `test_forge_copia_limpar_worktree` da develop segue presente.

## Delta → teste → resultado
| Item | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Merge: o módulo da regra roda onde os hooks rodam (tuplas do `forge-testes`) | `tests.test_testes_tocados` | módulo da regra ausente da tupla | passou |
| Regra de recusa da decisão a mão (inalterada) | `tests.test_decisao_a_mao_recusada` | escrita sem a frase | passou |

`python3 -m unittest tests.test_testes_tocados tests.test_decisao_a_mao_recusada`: `Ran 263 tests ... OK (skipped=1)`. Vermelho antes do verde e mutantes: sem mudança de guarda no delta; as specs de mutação do diff passam no CI do head.
