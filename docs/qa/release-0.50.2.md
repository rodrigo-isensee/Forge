---
tipo: qa
contrato: 1
pedido: release-0.50.2
branch: melhoria/marca-0.50.2
commit: 827543219bc8cbc2169d4a8d97a6ea8d02e7aa30
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: release-0.50.2 (PR 1575, E2.8, revalidação, volta 1 da marca)

- ci: 827543219bc8cbc2169d4a8d97a6ea8d02e7aa30 verde

Classe C, escopo incremental. Head `82754321`, base de integração `c047b2b4`. A 1.ª rodada (head `294ba50e`) reprovou por A1: test_forge_mutante pesava 235,6 s em `tests/pesos-d4.json`, acima do limite de 225 s. Esta rodada leu só o delta (`forge-check parecer delta`): o único arquivo do domínio do QA que mudou é `tests/pesos-d4.json`.

## Delta
`test_forge_mutante` passou a 81,9 s e ganhou as unidades `test_forge_mutante.Cobertura` (64,8 s) e `test_forge_mutante.Execucao` (89,0 s). Todas abaixo de 225 s. A1 fecha: `python3 -m unittest test_pesos_teto` rodado em `tests/` da cópia no head: 2 testes, OK. A parte 2/10 da suíte, vermelha antes, está verde no CI do head (3m49s).

## CI do head
`gh pr checks 1575` no `82754321`: as 10 partes da suíte, `bateria (passos)`, `bateria (verificações longas)`, `bateria (pareceres)`, python 3.14, instalação, mutação (lista e specs do diff), teto de pulados, `catraca (conferência)` verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
| Obrigação | Teste ou prova | Fronteira protegida | Resultado |
|---|---|---|---|
| Suíte inteira do head verde | 10 partes e `bateria` do head | peso por módulo no teto de 25% | passou |
| Pesos da suíte (marca) | `test_pesos_teto` local e na parte 2/10 | módulo acima de 225 s | passou (A1 fechado) |
| Demais itens da leva | parecer da 1.ª rodada, sem mudança no domínio | ver parecer anterior | mantido |

## Afrouxamento real (por item, mantido da 1.ª rodada; o delta não toca guarda)
- PR 1570 (AQ-5 aceita o commit só de parecer do próprio PR): afrouxamento real: sim.
- PR 1568 (registro de bug de QA pela regra por commit): afrouxamento real: sim, estreito.
- PR 1566 (fala citada pelo caminho gravado): afrouxamento real: sim, estreito.
- PR 1574 (`--codigo-em`): afrouxamento real: não.
- PR 1563 (agregador `bateria`): afrouxamento real: não; aperta.
- PR 1564, PR 1569, PR 1567: afrouxamento real: não.

O rótulo `afrouxa-regra` é do Jarvis; itens com `sim`: 1570, 1568 e 1566.

## Execução
- Mutantes: o delta é só dado de pesos, sem guarda; as specs do diff ficam verdes no CI (`mutação (specs do diff)`). Os 20 mutantes de 1570 da 1.ª rodada valem (código inalterado).
- Vermelho antes do verde: sem teste novo; `test_pesos_teto` era o teste que falhava na 1.ª rodada e passa agora.
- E2E e acessibilidade: não se aplicam (CLI da fábrica).

## Provas
- PQ-1: `git ls-remote origin refs/heads/melhoria/marca-0.50.2` = `827543219bc8cbc2169d4a8d97a6ea8d02e7aa30`, igual ao head local.
