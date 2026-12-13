---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-id-unico-no-pedido
commit: ea12303c335960338a538b73d445f8c7c2bb46de
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (MUTANTE-ID-UNICO, PR 1421, E1.1712)

## Escopo lido
- Diff `origin/develop...ea12303c`: 3 arquivos, 145 linhas, só teste e fragmento (`tests/test_mutantes_id_unico.py`, `tests/test_forge_mutante.py`, `changelog.d/v049-mutante-id-unico-no-pedido.md`). O merge da develop (ea12303c) não traz nada além do item.
- Commits: 2879f967 (teste e legado), c017fc85 (varredura das specs reais vai ao `test_forge_mutante`, E1.1673), dois merges da develop. Itens do Entregar com commit: teste de id único, legado congelado, varredura no `test_forge_mutante`, base atualizada.
- Teto H1: o diff é só teste e documentação; não conta linha de código.

## Verificação
- ci: ea12303c335960338a538b73d445f8c7c2bb46de verde
- nota do ci: run 49060437390, headSha conferido; suíte 10/10, instalação, verificações longas, teto de pulados, catraca (conferência) verdes; pendente só `bateria (espera parecer)`.
- Testes do diff rodados à mão no head: `python3 -m unittest tests.test_mutantes_id_unico` (4 testes, OK) e `tests.test_forge_mutante.SpecsDoForge` (1 teste, OK).
- `LEGADO` soma 277 pares pedido/id, igual ao Entregar.
- A regra copiada (`SUFIXO_DE_SPEC`, `pedido_da_spec`) é idêntica à de `bin/forge-mutante:510-517`, fora o `os.path.basename` (aqui recebe já o `arq.name`).
- Checklist: ausência e varredura de pasta afirmam mínimo (`assertGreater(len(specs), 1000)`); falha fechada em spec ilegível ou sem pedido, com teste do ramo por caso; mensagem cita pedido, id e arquivos, sem o conteúdo da spec (teste confere); a lista só encolhe, com teste do ramo "deixou de repetir". Sem guarda de código de controle mudada: não há mutante a declarar.

## Achados
- A1 (recomendado) tests/test_mutantes_id_unico.py:17 · regra da spec dividida copiada do bin/forge-mutante:510; se a ferramenta mudar, o teste segue a regra velha sem aviso. Cartão: importar da ferramenta quando o mapa do forge-testes estiver livre, ou teste que compare as duas.

## Sondas

## Parecer
Aprovado. O teste faz o que o cartão pede (id único por pedido entre as specs, legado congelado que só encolhe), com a regra de pedido da ferramenta, falha fechada e casos de borda cobertos; CI do head verde. A1 é recomendado: a cópia da regra está justificada no comentário e hoje bate com a ferramenta; vira cartão depois do merge.
