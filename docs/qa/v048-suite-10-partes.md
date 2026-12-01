---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-suite-10-partes
commit: c547c03a918f52a1750c411f243e61a8ed712078
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 suíte em 10 partes (PR 1085, E14.982)

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhum teste fora das 10 partes | `test_suite_partes.DivisaoPorUnidade.test_dez_partes_dos_modulos_reais_equilibram_pelos_pesos_medidos` (cada unidade em uma parte só, 10 partes, sem erro de plano); cada parte do CI confere que a divisão cobre todo o discover | parte 10/10 (limite superior) | passou (62 testes do módulo) |
| Divisão pelo tempo real | mesmo teste: maior carga a menos de 5% da média pelos pesos medidos | desequilíbrio | passou |
| ci.yml roda 10 partes | `test_ci_workflow` (11), mutantes M1 a M4 da spec nova (matriz, `--parte K/10`, `--somar-pulados 10`, `verdes = 11`) | matriz de 9 ou 11 partes, contagem 10 vs 11 | passou, mortos |
| `ci-reaproveita.py` aceita parte 10 | M5 (regex com 10) | parte 10 fora da regex | morto |
| Lista do agregador em `forge-check` com 10 partes, literal | M6 e `test_forge_pronto` (40) | parte faltando na lista | passou, morto |
| Specs de mutante antigas atualizadas, nenhum mutante sumiu | contagem origin/develop vs head: v046-ci-lote-e1 10/10, v047-ci-falhas-no-resumo 14/14, v047-ci-rapido-3 6/6, v048-ci-sem-repetir 14/14 | n/a | passou |
| Custo do corpus segue verde | `test_hooks_volta_corpus` (35 testes, CORPUS-CUSTO-CONTADOR; o literal no lugar do gerador mantém o contador) | custo do import | passou |

## Cenários e resultado real
- Todos os jobs do head em pass no `gh pr checks 1085`, incluindo as 10 partes da suíte e o teto de pulados; ficam pendentes só os dois checks que esperam este parecer e o rótulo do dono.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-suite-10-partes.json` morreram M1 a M6 (6/6, nenhum sobrevivente). Specs antigas, uma por chamada (pedidos diferentes): v046-ci-lote-e1 10/10 mortos; v047-ci-falhas-no-resumo 14/14; v047-ci-rapido-3 6/6; v048-ci-sem-repetir 13 mortos e M5 equivalente já declarado. Nenhum sumiu.
- Testes locais dos afetados: test_suite_partes 62 OK, test_ci_workflow 11 OK, test_forge_pronto 40 OK, test_hooks_volta_corpus 35 OK.
- Vermelho antes do verde: o teste novo é de contagem (10 partes); os mutantes M1 a M6 o provam, pois cada troca da contagem faz teste cair.
- Observação sem achado: comentários de rapida-partes-doze ainda dizem "um quinto" e "5 pernas" (ci.yml, linhas 84-85); só texto, sem efeito.

- ci: c547c03a918f52a1750c411f243e61a8ed712078 verde
