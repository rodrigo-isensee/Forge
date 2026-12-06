---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-guardas-1267
commit: 6da4b62d04ddfd71dd083431713d04caea35974a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049-mutante-guardas-1267 (PR 1279, E1.707)

- ci: 6da4b62d04ddfd71dd083431713d04caea35974a verde

Diff testado (base 6783ca1b): `tests/mutantes/v049-mutante-guardas-1267.json`, a classe `SoPareceresDepois` em `tests/test_entrega_ancestral_pareceres.py` e o fragmento de changelog. `bin/forge-check` não mudou.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| M1: guarda `not e_ancestral(raiz, x, head)` (bin/forge-check:3934) | `SoPareceresDepois.test_x_fora_da_historia_do_head_nao_vale` | x fora da história do head, com `x..head` só de parecer | passou; M1 morreu |
| M2: guarda `cod or not linhas` (bin/forge-check:3938) | `SoPareceresDepois.test_sem_commit_depois_de_x_nao_vale` | `x..head` vazio (head igual a x) | passou; M2 morreu |
| R-QA da catraca em :3934 e :3938 some | `tests/catraca.py --modo regras` | n/a | rc=0, sem saída |

## Cenários e resultado real
- Mutantes (só esta spec, `--processos 1`, FORGE_SUITE_PROCS=1; a 1ª tentativa recusou por carga acima do teto, sem executar nada, e a repetição rodou): `forge-mutante: pedido=v049-mutante-guardas-1267 rev=6da4b62d04dd spec=5e5c36c1209975372900de1adee2350ef2bb3710b87bb4f838307946485c4c9b`, `M1 · morreu · bin/forge-check:3934`, `M2 · morreu · bin/forge-check:3938`; saída 0.
- Catraca: `python3 tests/catraca.py --modo regras --base 6783ca1b50ccfa2f04cdfb59ebdb4e2fe2797285 --head HEAD --ramo melhoria/v049-mutante-guardas-1267` sem achado de R-QA, rc=0.
- Afetados: `python3 -m unittest tests.test_entrega_ancestral_pareceres.SoPareceresDepois`: 2 testes, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho 6783ca1b... --modulos test_entrega_ancestral_pareceres` terminou com "nenhum teste prova a mudança" (os 2 testes novos: "passa na base"). Esperado: o pedido não muda código de produção; as guardas já existiam. A prova de que os testes falham sem a guarda é a mutação (M1 e M2 mortos), não a base.
- Teste chamado direto cobre o comportamento real? Sim, para o que declara. Cada teste usa repositório git real da fixture e `bin/forge-check` carregado, e abre com um controle verde (o X da branch e o parecer depois de X valem) antes da asserção de falso, então só o ramo da guarda pode derrubá-lo. O único chamador real (bin/forge-check:3965) aplica a função a cada commit de `depois`; esse caminho segue coberto pelos testes de `EntregaDoPortao` e `VoltaDepoisDoPortao` da mesma suíte, que passam.
- CI do head 6da4b62d: `gh pr checks 1279` com tudo verde (suíte 1/10 a 10/10, bateria passos/pareceres/longas, instalação, catraca, catraca conferência, teto de pulados); resta só `bateria (espera parecer)` pendente, que espera este parecer.

## Histórico (linhas prontas)
- 2026-12-06: E1.707 entregue (qa-engineer-157): QA do PR 1279 no head 6da4b62d, APROVADO; M1 (:3934) e M2 (:3938) morrem pelos testes de SoPareceresDepois; catraca `--modo regras` sem R-QA; CI do head verde; sem achados.
