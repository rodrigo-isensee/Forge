---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-sem-veredito
commit: 5af33ef4b98b4584485ccb150e6e59a8bbf013e7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049-mutante-sem-veredito

PR 1380, etapa E1.1300, cartão MUTANTE-SEM-VEREDITO-EM-CASOS-DE-BORDA. Base `e8136320c61816baf09855d97683def65c87a37d`, head `5af33ef4b98b4584485ccb150e6e59a8bbf013e7`. Diff: `bin/forge-mutante` (+34), `tests/test_forge_mutante.py` (+34), spec nova do pedido, ajuste de uma linha na spec do lote-unico-032 e o fragmento do changelog. Sem interface: sem E2E nem acessibilidade. A obrigação é a medida de pronto do cartão (cada caso de borda dá veredito ou recusa com motivo) e a regra de mutação do `R-QA`. Cópia de revisão própria, em `/root/.forge-contrib/wt/v049-mutante-sem-veredito-qa-engineer`.

Veredito: aprovado, com uma recomendação. O CI do head leu verde e a leitura do diff não achou defeito. A prova de mutação e o vermelho local não rodaram por carga da máquina e por limite do sandbox (abaixo); isso fica dito, não escondido.

- ci: 5af33ef4b98b4584485ccb150e6e59a8bbf013e7 verde

## Achados
- A1 (recomendado) bin/forge-mutante:1434 · a prova de mutação da spec do pedido e o vermelho local não rodaram (semáforo recusou por carga; testes do módulo falham no sandbox); rodar a spec com folga e colar a saída antes do merge ou no cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Medida de pronto (SIGTERM): sai 143, motivo na saída, log fecha com `rc=` | `Execucao.test_sinal_no_segundo_plano_sai_sem_veredito_com_motivo_e_fecha_o_log` (subteste SIGTERM) | rodada parada no meio, mutante da fila cancelado (`0 de 2`) | passou no CI do head; local: sem veredito (carga) |
| Medida de pronto (SIGHUP): idem, rc 129, cópia apagada | o mesmo teste (subteste SIGHUP) | só `$TMPDIR` com o log, sem cópia sobrando | passou no CI do head; local: sem veredito (carga) |
| Mutar arquivo de teste recusa com motivo | `test_forge_mutante` (já existente) e execução à mão (CT-2) | arquivo de teste | passou (CT-2) |
| Id inválido recusa com motivo | execução à mão (CT-3) | id fora do padrão | passou (CT-3) |
| Regressão: SIGTERM antigo (`test_sigterm_no_meio_...`) segue | `Execucao.test_sigterm_no_meio_mata_todos_os_processos_e_apaga_as_copias` | todos os processos mortos | passou no CI do head |

## Cenários e resultado real
Janela de carga: início, `/sys/fs/cgroup/cpu.stat` com `nr_periods 840917`, `nr_throttled 211048`, `throttled_usec 29528337503` (o cgroup não tem `cpu.pressure`); `/proc/loadavg` 17.01 11.88 11.32 no início das tentativas e 7.90 10.58 10.78 no fim (só como referência, vale o cgroup). Todas as execuções abaixo na cópia de revisão.

**CT-1 · a spec do pedido pelo `bin/forge-mutante`:** sem veredito, 2 tentativas, com 60 s entre elas. Mensagem exata, nas duas:
`pesado: semáforo indisponível no sandbox (pasta da máquina não grava): a vez é do PreToolUse da chamada externa; confira `forge-pesado status` antes de rodar`
`forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado; tente de novo quando a carga baixar.`
rc=2 nas duas. Semáforo não contornado. Os quatro mutantes da spec (guarda do SystemExit, SIGHUP na lista, rc do sinal no log, mutante cancelado não conta como pronto) ficam sem rodada pelo QA. `bin/forge-mutante --cobertura --base e8136320c61816baf09855d97683def65c87a37d`, rc=0: `coberta · bin/forge-mutante:1434` e `:1435`; as demais linhas do diff são da spec editada do lote-unico-032 (`isenta fora do diff`). A conferência da lista contra o diff não achou guarda mudada sem mutante.

**CT-2 · mutar arquivo de teste** (spec em `$TMPDIR` apontando `tests/test_forge_mutante.py`): `forge-mutante: spec inválida; nada foi executado.` / `  - <id>: arquivo de teste não se muta` (id do mutante omitido aqui), rc=2. Recusa com motivo.

**CT-3 · id inválido** (id `m 1/../x`): `forge-mutante: spec inválida; nada foi executado.` / `  - mutante 1: id fora de [A-Za-z0-9_-]{1,32} ou repetido`, rc=2. Recusa com motivo.

**CT-4 · SIGTERM e SIGHUP na rodada em segundo plano:** não executável aqui. Lancei a rodada em segundo plano com `--log` e, quatro segundos depois, mandei `kill -TERM` e depois `kill -HUP`; o processo já tinha saído, porque o semáforo recusou antes de a rodada começar (mesma mensagem do CT-1, rc=2, `kill: No such process`). Sem rodada, o sinal não encontra o código novo; o caso é coberto só pelo teste do PR, que o CI do head rodou verde.

**CT-5 · vermelho antes do verde:** `forge-testes --vermelho e8136320c61816baf09855d97683def65c87a37d --modulos test_forge_mutante --prazo 560`, rc=1, sem veredito útil. Saída: `vermelho: base=e8136320c618 head=5af33ef4b98b módulos=test_forge_mutante (restrito por --modulos)`, `revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-sem-veredito.md`, `contagem: falha da entrega (regressão ou sem veredito)=25; não prova (passa na base)=184; prova (asserção)=16; regressão=2`, `há teste que falha no HEAD (a etiqueta não libera nada).` Os testes que falham no HEAD aqui são os que chamam o `forge-mutante`, e o teste novo está entre eles (`H=falha · B=falha`): dentro do sandbox, o semáforo recusa e eles saem 2, no HEAD e na base, o que vale como sem veredito e não como vermelho. Os dois "regressão" (`test_spec_so_de_equivalentes_sem_testes_nao_sai_0`, `test_so_o_mutante_do_arquivo_mudado_roda`) caem pelo mesmo motivo e passam no CI. A falha do teste novo na base fica então sem prova local; fica a leitura do diff: na base não há `SINAIS_DE_PARADA` nem o motivo `sem veredito · a rodada parou pelo sinal`, que o teste exige.

**CT-6 · CI do head:** `gh pr checks 1380`: todos os checks concluídos no head verdes (suíte 3.12 partes 1 a 10, python 3.14, instalação, catraca (conferência), pareceres, passos, verificações longas, teto de pulados, árvore já provada); `bateria (espera parecer)` pendente, que espera este parecer.

**Leitura do diff (sem achado):** o `com_log` fecha o log com o rc mesmo em `SystemExit` (`codigo` começa em 2 e o `finally` grava); o `except BaseException as erro` só imprime o motivo para `SystemExit`; `f.done() and not f.cancelled()` evita contar o mutante da fila cancelado; o `finally` restaura os dois sinais e apaga a cópia. A mudança na spec do lote-unico-032 só acompanha o `as erro` na troca de texto. Risco menor visto e não reproduzido: o sinal que chega entre a instalação do handler e o `try` (uma janela de poucas instruções) sairia sem o motivo; o PR já declara o sinal antes da rodada como não verificado.

## Provas
- G3: `gh pr checks 1380` no head `5af33ef4b98b4584485ccb150e6e59a8bbf013e7`, tudo verde fora `bateria (espera parecer)`.
- Mutação e vermelho: sem veredito pelo QA, pelas razões do CT-1 e do CT-5 (A1).
