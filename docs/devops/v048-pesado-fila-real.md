---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-pesado-fila-real
commit: 26ba4d92722860d47b7acc4e49a3ddc3b027382e
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-03
---
# Review de devops: v048-pesado-fila-real (PR 1155, E14.1529)

## Detalhes
- ci: 26ba4d92722860d47b7acc4e49a3ddc3b027382e verde

Escopo: nenhum arquivo de `.github/`, `Dockerfile*`, `compose*` ou IaC mudou (`git diff origin/develop...HEAD`); o diff é `bin/forge-pesado`, `hooks/pesado.py`, testes, spec de mutantes e fragmento de changelog. O parecer existe pelos gatilhos da classe C, não por mudança de pipeline.

CI do head: `gh pr checks 1155` com suíte 1/10 a 10/10, teto de pulados, instalação, verificações longas, passos, pareceres e catraca verdes; só `bateria (espera parecer)` fica pendente, como esperado até os pareceres.

Mutantes da spec do item (`tests/mutantes/v048-pesado-fila-real.json`), rodados com carga 7,21: PF-M1 a PF-M12 morreram. PF-M11 morreu por erro do teste declarado sob o mutante, que passa sem ele; vale como morte.

Leitura do código: a recusa por teto (`bloquear`, exit 2) sai pelo `finally`, que fecha e apaga a senha da fila, então recusar não deixa senha órfã. `vivas`, `trava` e `agora` sempre estão definidos ao chegar na recusa (o laço roda ao menos uma vez). A nova leitura de `pesado.json` em `forge-pesado status` só lê. Sem custo (`R-CUSTO`) e sem escrita na `main` (`R-MAIN`).

## Achados
- A1 (recomendado) hooks/pesado.py:529 · o comentário final "sem vigia de prazo: o hook nunca recusa (REMOVER-TRAVA-PESADO)" e o docstring do módulo ficam parcialmente desatualizados: agora recusa para mutante e suíte dirigida.
