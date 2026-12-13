---
tipo: qa
contrato: 1
pedido: release-0.49.7
branch: melhoria/v049-release-0497b
commit: 9b6240bee3c8fde651a97ab312e9874dd2ce6391
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: release-0.49.7 (leva origin/main..9b6240be)

- ci: 9b6240bee3c8fde651a97ab312e9874dd2ce6391 verde

CI de referência: sem PR da branch, o run `CI` do push na develop no 9b6240be (run 49058583727) concluiu `success`. Sem suíte nem mutação aqui (R-QA, classe C): visão da leva contra a main, sem retestar item a item; cada item tem os três pareceres aprovados.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| a leva é os itens da 0.49.7, sem item a mais ou a menos (Escopo: o PR 1424 fica para a versão seguinte) | CT-01: `git diff origin/main..HEAD`: `bin/forge-ritmo` +59 (aviso do limite da conta), `changelog.d/v049-ritmo-aviso-limite.md` ainda presente, e o `## [0.49.7]` do CHANGELOG sem a entrada dele; o merge 846e0eb7 (PR 1424) é ancestral do 9b6240be | item fora de escopo dentro da leva | falhou (A1) |
| cada item tem parecer de QA aprovado, sem bug aberto | CT-02: os 22 pareceres de QA novos em `docs/qa/` (fora `bugs/`) com `parecer: aprovado` e sem `bugs_criticos`/`bugs_altos` acima de 0; o único relato novo em `docs/qa/bugs/` (`v049-vagas-disparados-projeto-git-falho`) está "fechado no head 068cad8f" | bug alto aberto na leva | passou |
| versão e CHANGELOG batem | CT-03: `.claude-plugin/plugin.json` em 0.49.7 e seção `## [0.49.7] - 2026-12-12` com 20 entradas | manifesto divergente | passou |
| as specs de mutante da leva apontam o trecho no lugar | CT-04: `forge-mutante --conferir --base origin/main` sobre as 27 specs mudadas: nenhuma acusa trecho fora do lugar; a saída só traz "id de mutante repetido" entre pedidos (a conferência junta as specs de vários pedidos; a unicidade do id é por pedido, regra da própria ferramenta) | spec velha que não casa | passou |
| CI do head | CT-05: ver a linha `ci:` | check vermelho | passou |

## Achados
- A1 (bloqueante) changelog.d/v049-ritmo-aviso-limite.md:1 · o PR 1424 (forge ritmo, limite da conta) está no 9b6240be, mas o Escopo do pedido o põe fora ("vai na versão seguinte") e o CHANGELOG 0.49.7 não o cita; a 0.49.7 sairia com código sem entrada e com o fragmento sobrando. Decidir com o dono: tirar da leva ou incluí-lo e juntar o fragmento.
