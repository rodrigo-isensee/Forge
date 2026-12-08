---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-qa-janela-carga
commit: 7abcb5fb0cc667b52d33c4f0054fc065d0a8ae49
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.988, PR 1324, cartão SUG-JANELA-DE-CARGA-QA)

- ci: 7abcb5fb0cc667b52d33c4f0054fc065d0a8ae49 verde (run 48080368307, headSha conferido; fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam o parecer)
- teste do item: `python3 -m unittest tests.test_qa_janela_carga` · `Ran 12 tests ... OK` (FORGE_SUITE_PROCS=1, load1 abaixo de 10)
- mapa: `bin/forge-testes --listar skills/qa-testing/SKILL.md` lista `test_qa_janela_carga`
- guardas: nenhuma linha de guarda em código (a tupla do MAPA é dado); sem mutante a declarar

## Achados
- A1 (bloqueante) skills/qa-testing/SKILL.md:46 · Manda ler só `cpu.pressure`, ausente com PSI desligado no kernel (sonda S1 neste host); aí todo parecer de velocidade ou E2E sai inconclusivo. O cartão dizia `cpu.pressure, cpu.stat`: cite `cpu.stat` (usage/throttled) quando o `cpu.pressure` não existe, e ajuste o teste.

## Sondas
- S1 · `ls /sys/fs/cgroup/cpu.pressure /proc/pressure` (kernel 6.12 uek, cgroup2) · espera: arquivo presente para a regra ser cumprível · obtido: No such file or directory nos dois; `/sys/fs/cgroup/cpu.stat` presente (usage_usec, user_usec, system_usec)

## Parecer
Reprovado. O item faz o que o cartão pede no formato (3 linhas, até 100 colunas, item anterior preservado, sem prometer comando do Forge, CI verde com neutralidade e métricas), mas a fonte única que o texto exige não existe em hosts sem PSI, inclusive o desta fábrica: ali a regra vira "inconclusivo sempre". O cartão no quadro trazia `cpu.stat` como segunda fonte; o texto a perdeu. Ajuste: na linha 46, "`cpu.pressure`, ou `cpu.stat` quando ele não existe" (refluindo o item até 100 colunas), e no teste aceitar a alternativa, com um caso que reprove o item sem ela. Severidade: bloqueia (defeito provado pela sonda S1).
