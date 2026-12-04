---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-piso-pelo-cgroup
commit: 2d7944155e9b139602f8be6473acf426b34b2063
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v048 (piso de memória e núcleos pelo cgroup), 1.ª rodada

E14.1487, PR #1147 (classe C), head 2d794415 sobre a develop 800ed5e4. Diff lido inteiro: `bin/forge_apoio_testes.py`, `hooks/agentes.py`, `scripts/suite-paralela.py`, `tests/test_piso_cgroup.py`, `tests/mutantes/v048-piso-pelo-cgroup.json` e o fragmento `changelog.d/v048-piso-pelo-cgroup.md`.

- ci: 2d7944155e9b139602f8be6473acf426b34b2063 verde
- Tamanho (H1): cerca de 66 linhas de código (25 no módulo de apoio, 18 no hook, 23 na suite-paralela), um comportamento: o limite do container entra quando é menor que o do nó.
- Mutantes declarados: `forge-mutante tests/mutantes/v048-piso-pelo-cgroup.json` no head 2d794415: M1 a M13 morreram (M10, M12 e M13 por erro do teste declarado, que passa sem o mutante).
- Testes do diff: `python3 -m unittest tests.test_piso_cgroup`, 9 testes, OK.

## Achados
- A1 (recomendado) tests/mutantes/v048-piso-pelo-cgroup.json:86 · 13 mutantes num arquivo só; a skill pede `<pedido>-2.json` a partir do 9.º. A catraca aceitou; separar M9 a M13 num segundo arquivo na próxima mexida.
- A2 (recomendado) docs/hooks.md:116 · o texto do hook agentes ainda diz que o teto e o piso leem só `/proc/meminfo` e nproc; falta citar o limite do cgroup v2 (memory.max, cpu.max) e o nó como reserva.

## Sondas

## Parecer
Aprovado. Faz o que o E14.1478 pede: `limites_do_cgroup` lê memory.max, memory.current, memory.stat (inactive_file) e cpu.max, devolve None em "max", arquivo ausente ou ilegível, e o hook e a suite-paralela usam o menor entre o nó e o container. A produção (`medir()` sem argumento) passa `simulado=False` e lê o cgroup real; com `/proc` simulado só o `FORGE_CGROUP` vale, o que mantém os testes antigos determinísticos. `FORGE_NPROC` segue tendo precedência. O ZeroDivisionError de `cpu.max` com período 0 é o A1 da segurança, já nas ideias; não repito. Sem ADR nova: correção de medida dentro do `R-TETO`. Os dois recomendados acima viram cartão depois do merge.
