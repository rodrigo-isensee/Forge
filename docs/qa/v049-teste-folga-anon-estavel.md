---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-folga-anon-estavel
commit: bd9e11afdf7d2c772feb49209fb126d05fb39b5d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049-teste-folga-anon-estavel

- ci: bd9e11afdf7d2c772feb49209fb126d05fb39b5d verde

## Escopo
Diff contra a base add31a5d: `tests/test_folga_anon_kernel.py` (só o teste `test_sonda_s5_medir_nao_passa_do_memavailable`) e o fragmento `changelog.d/`. Produção intocada; sem spec de mutantes (só teste).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.1419/S5: `medir()` com `FORGE_CGROUP` forjado nunca passa do MemAvailable | `test_sonda_s5_medir_nao_passa_do_memavailable` | folga do cgroup (64 GiB) acima do MemAvailable (3 GiB) | passou |
| Teste não depende da máquina | o mesmo | `/proc` e cgroup forjados (`FORGE_PROC`, `FORGE_CGROUP`); valor fixo | passou |
| A prova continua (cai com o defeito) | o mesmo, com `min` trocado por `max` | `hooks/agentes.py:188` | passou (cai) |

## Provas
- Módulo: `python3 -m unittest tests.test_folga_anon_kernel` → `Ran 15 tests ... OK`.
- Prova de queda, em cópia descartável do head (`git archive`, `min(livre` trocado por `max(livre` na linha 188): `AssertionError: 64.0 != 3.0`, `FAILED (failures=1)`. O mutante da descrição do PR se reproduz.
- Independência da máquina: o teste lê só o `meminfo` do `/proc` forjado (3 GiB) e o cgroup forjado; não resta leitura do `/proc/meminfo` real no arquivo (`grep`: só a escrita do forjado). A asserção prévia `limites_do_cgroup()[0] == 64.0` mostra que, sem o MemAvailable, a folga passaria; então `== 3.0` só vale pelo `min`. Igualdade contra valor fixo no lugar de `<=` contra valor móvel: mais forte e sem oscilação.
- Vermelho antes do verde: é correção de teste existente; a queda sob o defeito acima cumpre o papel.
- CI do head: `gh pr checks 1389` todo verde (suíte em 10 partes, instalação, teto de pulados, catraca) fora `bateria (espera parecer)`, que aguarda este parecer.
- Janela de carga: não se aplica (sem velocidade nem E2E).
