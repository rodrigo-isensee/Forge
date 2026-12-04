---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-o7-medida-container
commit: 68ba8c417f14035191dbc13be9c8652e2667eec7
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049, O7: o semáforo e o hook pesado medem o container pelo cgroup v2 (PR #1195, E1.283)

Primeira rodada, com o diff inteiro `7a1469ee..68ba8c41`. São 8 commits e 9 arquivos: `hooks/agentes.py` (+30 −4), `hooks/pesado.py` (+3 −3), o teste novo `tests/test_agentes_medida_cgroup.py`, os ajustes em `tests/test_pesado_livre.py` e `tests/test_maquina.py`, as specs `tests/mutantes/v049-o7-medida-container.json` (nova), `v048-piso-pelo-cgroup.json` e `v048-semaforo-livre.json`, e o fragmento do changelog.

- ci: 68ba8c417f14035191dbc13be9c8652e2667eec7 verde

Os check-runs do head `68ba8c41` foram lidos pela API pública do GitHub, porque o `gh` está sem login nesta sessão. Todos estão em `success`: as 10 partes da suíte, `instalação (python 3.14)` (e2e), `bateria (verificações longas)`, `bateria (python 3.14)`, `bateria (passos)` e `teto de pulados`. Ficam fora os dois `catraca` em `failure`, que esperam o parecer e o rótulo. Os `skipped` são os jobs de push na develop.

## O que foi conferido
1. **Faz o que o cartão pede.** O cartão é E1.272, pela ordem do dono de 04/12.
   - `medir` lê `memory.max` menos o uso quando o cgroup tem um limite numérico, e aí não lê o `/proc`.
   - A carga vem do aperto em `cpu.stat`: o `nr_throttled` subiu desde a leitura anterior. A carga cheia é o `cpu.max`.
   - Sem cgroup legível, `medir` cai no `loadavg` e no `MemAvailable` e avisa uma vez por processo.
   - Em `pesado.livre`, a folga é `max(piso, FOLGA_GB=3)`, ou seja, 3 GB livres no total. Isso bate com a decisão do time registrada no histórico (16:19). O piso do projeto, quando maior, continua valendo (`test_piso_do_projeto_maior_que_a_folga_continua_valendo`, `test_maquina` com piso 4).
2. **Escopo das specs fora do brief do autor: ficam.**
   - `v048-piso-pelo-cgroup.json`: o M3 e o M10 apontavam para o `min(memoria, livre)` e para o `if livre is not None and memoria is not None`. O item removeu essas linhas de propósito, porque o cgroup legível passou a decidir sozinho. Sem a fonte, a spec quebrava o CI.
   - O M8 da mesma spec ganhou o fim da docstring de `limites_do_cgroup` como contexto. Era preciso: `aperto_da_cpu` repete a mesma linha de guarda. A guarda e o teste continuam os mesmos, sem afrouxar. Rodei o M8 só: morreu em `hooks/agentes.py:103`.
   - O M3 de `v048-semaforo-livre.json` acompanha o `max`: morreu em `hooks/pesado.py:189`.
   - A spec `v049-o7-medida-container.json` é a declaração exigida para as guardas novas.
3. **Guardas e mutantes.** As guardas mudadas são `agentes.py` 135, 139, 143, 153, 155 e 156, e `pesado.py:189`.
   - `forge-mutante --processos 1 tests/mutantes/v049-o7-medida-container.json`: os 10 morreram. O M3 morreu por erro do teste sob o mutante.
   - `--conferir --base 7a1469ee`: os trechos estão no lugar.
   - `--cobertura --base 7a1469ee`: tudo coberto. A isenta da guarda removida está registrada.
4. **Testes afetados.** Foram só os afetados, pela ordem do dono de 04/12.
   - `tests.test_agentes_medida_cgroup` e `tests.test_pesado_livre`: 18 OK.
   - Os 2 testes mudados de `tests.test_maquina.FilaPesada`: OK.
5. **Tamanho e regras.**
   - Cerca de 37 linhas de código, um comportamento só (H1).
   - `R-CUSTO`: nada pago.
   - `R-NEUTRO`: nada de projeto.
   - Commits em Conventional Commits, em português.

## Achados
- A1 (bloqueante) tests/test_agentes_medida_cgroup.py:53 · Com 4,5 GB livres, o teste exige espera, a regra antiga (piso 2 + folga 3), que a volta 1 trocou por max(piso, 3). Passa por acaso: 3.5*GB grava "3758096384.0", o int() falha e o medir cai no /proc com load 99 (S1). Use bytes inteiros e a fronteira 3,1/2,9 GB livres.
- A2 (recomendado) hooks/agentes.py:143 · O aperto só conta a partir da 2.ª leitura no mesmo processo, e cada hook é um processo novo. A 1.ª decisão de esperar_a_vez ignora a CPU, mesmo com o container estrangulado (S2). Sugestão: cpu.pressure (PSI avg10, sem base) ou a leitura anterior gravada na pasta da máquina.
- A3 (recomendado) tests/mutantes/v049-o7-medida-container.json:96 · A spec tem 10 mutantes. Acima de 8, a prática do item pede uma segunda spec (-2.json) com o M9 e o M10.
- A4 (recomendado) hooks/agentes.py:158 · Com memory.max "max" (cgroup legível, sem limite), o aviso diz "sem cgroup v2 legível", o que é impreciso. O aviso sai uma vez por processo, logo em todo hook, forge-status e forge-check fora de Linux. Sugestão: texto que separe "sem limite" de "ilegível".

## Sondas
- S1 · FORGE_CGROUP simulado com memory.max 8 GB, memory.current f"{3.5*GB}" e FORGE_PROC com loadavg 99; agentes.medir() · espera: (0.0, 4.5, 8.0) e livre True pela regra max(piso, 3) · obtido: (99.0, 953.67, 953.67), o /proc; com loadavg 0.1, livre True
- S2 · processo novo, cgroup com memory.max 12 GB, current 2 GB, cpu.max 4 núcleos, cpu.stat nr_throttled 999 de 1000; pesado.livre(vivas=1, nproc=4) · espera: a CPU pesar na decisão · obtido: True, a CPU não conta na 1.ª leitura

## Parecer
**Reprovado** no head `68ba8c417f14035191dbc13be9c8652e2667eec7`. O código de produção faz o que o cartão pede, e os mutantes e o CI estão verdes. Um teste do caminho do cgroup, porém, afirma a regra de folga que a volta 1 removeu e só passa porque cai no `/proc` (A1, S1). Com isso, a fronteira dos 3 GB no total fica sem teste nesse caminho. A correção fica no teste, sem mexer no código.

- A1 bloqueia: gravar bytes inteiros e conferir 3,1 GB livres admite e 2,9 GB espera.
- A2, A3 e A4 são recomendados e viram cartão depois do merge.
- O A2 é o mais relevante: na prática, o aperto da CPU só pesa depois que uma tentativa já esperou por outro motivo. Se o time quiser trazê-lo para este item, ele precisa ser promovido com `critério mudou:`.
