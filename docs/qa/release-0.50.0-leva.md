---
tipo: qa
contrato: 1
pedido: release-0.50.0
branch: melhoria/v049-release-0500b
commit: f3bb4bd07093c49b56df4ca0d215586025facabb
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: release-0.50.0, leva origin/main..e20d66f6 (E2.2)

- ci: e20d66f61476606ecb5ceeed0ebd652317f9cba6 verde

CI do push da `develop` em e20d66f6: `gh run list --commit e20d66f6...` mostra o run `CI` (evento push) `completed`/`success`. Não houve rerrodada da suíte inteira (PARECER-LE-O-CI).

## Escopo testado
Leva de 207 commits e 203 arquivos (+9554/-284) contra a `main` 0197158e: 42 arquivos de `bin/`, `hooks/`, `scripts/`, `tests/catraca.py` e testes, 62 specs de `tests/mutantes/`, pareceres, skills e agentes. Versão 0.50.0 em `plugin.json`; `changelog.d/` só com o README (fragmentos juntados) e `## [0.50.0]` no CHANGELOG.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Marca da 0.50.0 coerente (manifesto, CHANGELOG, fragmentos apagados) | conferência direta de `plugin.json`, `CHANGELOG.md`, `changelog.d/` | fragmentos todos juntados (só README resta) | passou |
| Código tocado da leva (bin, hooks, scripts, catraca) | os 30 módulos `tests/test_*.py` novos ou mudados no diff, rodados à mão | `n/a` | passou: Ran 2126 tests in 1627.193s, OK (skipped=1) |
| Leva inteira no CI | run `CI` do push da develop em e20d66f6 | todas as partes da suíte, mutação, instalação | passou (success) |

## Cenários e resultado real
- Módulos rodados: `python3 -m unittest` sobre os 30 módulos `tests/test_*.py` do `git diff --name-only origin/main..HEAD`, na cópia `/root/.forge-contrib/wt/v049-release-0500b-qa-engineer`: `Ran 2126 tests in 1627.193s`, `OK (skipped=1)`, rc=0. As linhas `catraca: a API do GitHub não respondeu` na saída vêm de testes que simulam falha da API.
- Mutantes: `bin/forge-mutante --processos 4` sobre três specs (fechar-raiz-pedidos, pr-slug-mensagem, placar-duracao) não rodou: "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado". Sem veredito local; a prova de mutação da leva vale pelo job de mutação do CI do mesmo sha (verde) e pelos pareceres de QA de cada PR já mesclado. Nenhum mutante dado por aprovado à mão.
- Vermelho antes do verde: os testes novos da leva vêm dos PRs já mesclados, cada um com o parecer do seu PR; esta passada não achou teste novo sem parecer.
- Janela de carga: início da rodada com load1/nproc em 1.00 (acima do teto 0.75, medido pelo `forge-mutante`); a suíte passou mesmo assim, sem teste instável visto. Leitura do cgroup (`cpu.pressure`) não feita: registro como limite desta passada.
- Bugs abertos: nenhum.
