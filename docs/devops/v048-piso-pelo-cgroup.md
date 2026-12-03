---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-piso-pelo-cgroup
commit: 2d7944155e9b139602f8be6473acf426b34b2063
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-03
---
# Review de devops: v048 (piso de memória e núcleos pelo cgroup)

E14.1492, PR 1147 (classe C), head 2d794415. Instância revisora, não a autora. Nenhum arquivo de `.github/`, `Dockerfile*`, `compose*` ou IaC mudou: o gatilho é a leitura do cgroup do container em `hooks/agentes.py` e `scripts/suite-paralela.py` (diagnóstico das quedas, `docs/devops/container-cai-0312.md`). Aprovado, sem achado.

- ci: 2d7944155e9b139602f8be6473acf426b34b2063 verde

## Detalhes
- CI do head: o run 47105811134 do `Revisar-sha` concluiu verde (instalação 3.14, bateria, verificações longas, suíte 3.12 partes 1 a 10, teto de pulados, bateria 3.14); os `skipping` são os jobs de push na develop e a cobertura informativa. Os descendentes (`00ec224f`, `ca1548a7`, `3a720c24`) diferem só em `docs/qa/`, `docs/reviews/`, `docs/security/`; seus runs ainda estavam na fila do runner na leitura e não entram nesta conta.
- Leitura do cgroup v2 dentro do container: `bin/forge_apoio_testes.py:13-35` lê só `memory.max`, `memory.current`, `memory.stat` (`inactive_file` descontado, o que o kernel recupera) e `cpu.max`; só `read_text`, sem gravação nem subprocesso. Memória livre = limite menos uso sem cache; núcleos = `cota/período`, no mínimo 1. É o que o container que caía via como teto, e o nó via o servidor inteiro.
- Runner do CI e estação sem limite: provado nesta estação (cgroup2fs, raiz sem `memory.max` nem `cpu.max`): `limites_do_cgroup()` devolve `(None, None, None)` e vale o nó, como antes. É o mesmo caso do runner hospedado (cgroup raiz da VM, ou sub-cgroup com `max`): `int("max")` cai no `ValueError`, o campo fica None. A suíte do CI passou com a mudança, então o runner não regride.
- Reserva no nó: `hooks/agentes.py:141-143` e `scripts/suite-paralela.py:261-263` fazem `min(nó, container)` e só quando os dois existem; `hooks/agentes.py:121` e `scripts/suite-paralela.py:241-244` fazem `min(núcleos do nó, cpu.max)`. Nunca sobe a memória nem os núcleos vistos. cgroup v1, arquivo ausente ou ilegível: nó. Limite só no cgroup pai (filho com `max`) também cai no nó: reserva aceitável, o ganho cobre o caso do container direto.
- Custo do hook: medido, `limites_do_cgroup()` leva 0,02 ms por chamada; com a carga do módulo pelo arquivo a cada chamada, 0,32 ms. Desprezível ante o `medir()` por disparo; sem processo novo, sem rede, sem custo de CI (`R-CUSTO`): 0 minuto novo além da suíte que já roda.
- `FORGE_CGROUP` (raiz alternativa para teste) só pode baixar o piso, por isso não é escape novo; o A1 recomendado da segurança (`cpu.max` com período 0) foi às ideias, não se repete aqui.
- Ferramentas: `python3 -m unittest tests.test_piso_cgroup` (9 testes, OK), sonda do módulo com a leitura real e cronometrada. `actionlint` e `shellcheck` não se aplicam: sem workflow nem script de shell no diff.

## Custo e rollback
Sem minutos de CI novos nem recurso novo. Volta: reverter o commit; o hook e a suite-paralela voltam a medir só o nó, sem estado, sem migração.
