---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-publicacoes-ci
commit: d76871e85fefb5083cd532f7455ac04f72fdd37a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1078), PR 1340, PR-2 do desenho catraca-aprovado-forjado, volta 2

Base `a26f36fb`, head `d76871e8`. Revalidação (H3, `R-REVIEW`): li só o delta de `forge-check parecer delta` (`98b35926..d76871e8`, domínio código e testes): `tests/mutantes/v049-catraca-publicacoes-ci.json` ganhou dois mutantes da guarda do `--help` em ci.yml:730, um com `if true` e outro com `if false`. O `.github/workflows/ci.yml` não mudou. O restante do delta está em `docs/qa/` e `docs/reviews/`.

## Revalidação dos achados
- **A5 (resolvido):** a guarda `if ... grep -q -e '--publicacoes'` em ci.yml:730 tem agora os dois mutantes declarados. Rodei só esses dois mutantes da spec, com `forge-mutante --ids` e `--processos 1`, e os dois morreram em ci.yml:730. `forge-mutante --cobertura --base a26f36fb` sai 0 e não aponta mais `sem mutante · ci.yml:729`.
- A1 a A4, A6 e A7 ficam como no parecer anterior (commit 6c3d0d3b). O delta não os toca.

## Verificação
- ci: d76871e85fefb5083cd532f7455ac04f72fdd37a verde
- `gh pr checks 1340` no head `d76871e8`: a suíte (10 partes), `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `instalação (python 3.14)` e `catraca (conferência)` estão verdes. Ficam pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. O `ci.yml` é protegido, então o rótulo é do dono.

## Parecer
Aprovado no head `d76871e8`. O único bloqueante (o resto do A5) está resolvido, a cobertura de mutantes está limpa e o CI do head está verde.
