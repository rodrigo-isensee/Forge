---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-h10-ligacao-voltas
commit: 133d6b3ba7d71cbf0e100539b2db8d7bedb2904d
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-15
---
# Review de devops: v049-h10-ligacao-voltas

- ci: 133d6b3ba7d71cbf0e100539b2db8d7bedb2904d verde via 3a1fa0634c774873aea2799ba0af0684823462a1

## Achados

## Detalhes
Aprovado. Escopo: `bin/forge-testes`, as duas specs em `tests/mutantes/` e o CI do head. Nenhum arquivo de `.github/`, `Dockerfile*`, `compose*` ou IaC foi tocado.

- Mapa de testes (`bin/forge-testes`): o diff é só a inclusão de `test_voltas_entrega_ligacao` em `FORGE_CHECK`, que lista os módulos que executam o `bin/forge-check`. O teste novo roda o ctx real do `forge-check`, então o lugar é esse. `forge-testes --listar bin/forge_voltas.py` seleciona `test_voltas_entrega` e `test_voltas`, e o teste `MapaDoForgeCheck` passou nas partes da suíte.
- Specs de mutação: `v049-h10-ligacao-voltas.json` e `v049-h10-ligacao-voltas-2.json` (executor unittest) apontam para `bin/forge_voltas.py` e `bin/forge-check`, com testes existentes (os seis de `test_voltas_entrega_ligacao` e um de `test_voltas_entrega`). Os dois jobs "mutação (specs do diff)" e o de lista das specs passaram.
- CI do head (3a1fa063, que soma só pareceres sobre o 133d6b3b, diff em docs/reviews/, docs/qa/ e docs/security/): `gh pr checks 1497` com todos verdes (suíte 1/10 a 10/10, python 3.14, passos, pareceres, verificações longas, instalação, teto de pulados, mutação, árvore já provada). Pulados são só os jobs de push na develop e a cobertura informativa. Ficam fora `bateria` e `catraca`, que já estão verdes neste head.
- Ferramentas: `actionlint` e `zizmor` não se aplicam (sem workflow no diff).

## Custo e rollback
Nenhum minuto novo além do CI do PR; sem recurso pago (`R-CUSTO`). Volta: reverter o merge; o mapa e as specs não têm estado.
