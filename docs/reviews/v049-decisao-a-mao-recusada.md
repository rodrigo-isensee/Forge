---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: 105e0b467b7a7c40abdd535ce0eeae82b110d0ed
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049 (E1.2960, PR 1579, revalidação do merge da develop no head 105e0b46)

## Achados
- A1 (recomendado) tests/mutantes/v049-decisao-a-mao-recusada-7.json:64 · segue das rodadas anteriores, sem mudança no delta: a isenta de `meu.st_nlink > 1` é velha (o `forge-mutante --cobertura` já a dá coberta por mutantes declarados). Tire-a da spec na próxima mexida.

## Parecer
Aprovado no head `105e0b46`, revalidação do merge da develop `edd14bfe` (volta de conflito). afrouxamento real: não.

- ci: 105e0b467b7a7c40abdd535ce0eeae82b110d0ed verde
  run 50514395674 (headSha conferido, completed/success): suíte 3.12 nas 10 partes, mutação das specs do diff (`v049-decisao-a-mao-recusada*.json` e as duas do `v048-historico-sem-remover-selo`), instalação, verificações longas, teto de pulados e catraca (conferência) verdes.

**Delta lido** (`forge-check parecer delta docs/reviews/v049-decisao-a-mao-recusada.md --base develop`, intervalo `5a5fffa3..105e0b46`, sem o que veio da base; no domínio: `bin/forge-testes`, `tests/test_testes_tocados.py`). Nada fora dele foi relido.

**Merge `105e0b46`:** o único conflito foi no `bin/forge-testes`, na tupla `FORGE_CHECK`. O `--cc` mostra a resolução pelos dois lados: `test_forge_copia_limpar_worktree`, da develop, e `test_decisao_a_mao_recusada`, da branch. Conferido por leitura da tupla nas duas pontas: contra `origin/develop` (`edd14bfe`), a branch só acrescenta `test_decisao_a_mao_recusada`, nada some e não há duplicata. As outras mudanças do `bin/forge-testes` no intervalo (o `MAPA` de `bin/forge-copia` e do `forge-atualizar`) vêm da develop, sem conflito. O mesmo vale para o `tests/test_testes_tocados.py`, que ganhou a entrada `test_forge_copia_limpar_worktree`. Os dois módulos existem em `tests/`. A spec do A1 e o código da branch (`hooks/`, `bin/forge_dono.py`, `tests/test_decisao_a_mao_recusada.py`) não mudam no intervalo.

**Rodado nesta revisão:** `python3 -m unittest tests.test_testes_tocados` deu 246 testes OK (1 pulado). O `forge-testes --listar bin/forge-testes` pede a suíte completa, e quem a roda é o CI, verde acima.

**Teto (H1):** o delta não traz código novo da branch, só a resolução do conflito.

**Afrouxamento real: não.** Nenhuma guarda muda no delta e nenhum item de `invariantes` muda. A tupla só ganha módulos.
