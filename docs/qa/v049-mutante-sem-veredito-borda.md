---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-sem-veredito-borda
commit: 57725de7bee9a4952e5a89e5d9f5b4e38eccb1d3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 mutante-sem-veredito-borda (PR 1414, E1.1628, correção E1.1604)

O head do PR passou de 57725de7 para 94dc393c só com o commit de parecer do review (`docs/reviews/`); o código testado é o do 57725de7 (`git diff 57725de7 94dc393c` = 1 arquivo, o parecer do review).

- ci: 57725de7bee9a4952e5a89e5d9f5b4e38eccb1d3 verde

## Critério → teste → resultado
| Critério (obrigação) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| SIGINT na rodada em segundo plano sai 130, com a linha `sem veredito` e o motivo, sem traceback, log fechado com rc=130 (E1.1604) | `Execucao.test_sinal_no_segundo_plano_sai_sem_veredito_com_motivo_e_fecha_o_log` [SIGINT] | o `KeyboardInterrupt` que antes escapava do ramo do sinal | head: ok; base: falha em `assertNotIn("Traceback", erros)` |
| SIGTERM e SIGHUP seguem 143 e 129 (não regressão) | mesmo teste, subtestes [SIGTERM] e [SIGHUP] | saída `128 + sinal` e mesma mensagem | head: ok (3 subtestes passaram) |
| Guarda do `isinstance(erro, KeyboardInterrupt)` | M1 | a conversão | morreu |
| `raise erro` relança o convertido, não o original | M2 | o relance | morreu |

## Cenários e resultado real
Vermelho antes do verde (numa cópia em `$TMPDIR` do head, só `bin/forge-mutante` trocado por `git show 711643cd:bin/forge-mutante`, comando `python3 -m unittest tests.test_forge_mutante.Execucao.test_sinal_no_segundo_plano_sai_sem_veredito_com_motivo_e_fecha_o_log`): a base falha no subteste `[SIGINT]` (`AssertionError: 'Traceback' unexpectedly found`, `KeyboardInterrupt` em `as_completed`). No head, o mesmo comando: `Ran 1 test in 2.839s · OK`. O `forge-testes --vermelho` e o `forge-mutante` não rodaram aqui: o semáforo da máquina saiu 3 e a carga estava acima do teto (load1/nproc 1.00 contra 0.75); o vermelho foi feito à mão, com o mesmo efeito (base falha, head passa), e o `forge-mutante` rodou no review do tech-lead (M1 e M2 morreram, rc 0).

Mutantes refeitos à mão (cópia do head com `sed`, mesmo teste): M1 (`KeyboardInterrupt` por `SystemError`) falha com traceback no stderr; M2 (`raise erro` por `raise`) falha igual. Os dois morrem pelo subteste [SIGINT]. Cada linha de guarda mudada tem mutante (AR-1); o ramo do sinal que já existia (E1.1282) segue guardado pelos subtestes SIGTERM e SIGHUP (AR-2: o teste cai sem a guarda). Nada que recusa passa a passar.

`python3 -m unittest tests.test_forge_mutante` inteiro, sem outra carga minha, em 206 s: `Ran 227 tests · FAILED (failures=46)`. O autor viu 47 de 227: a falha repete e é de ambiente (semáforo "pasta da máquina não grava" no sandbox e carga alta), não do diff; o teste do SIGINT, rodado sozinho, passa. Essa rodada local não decide: vale o check `bateria` do 57725de7 no CI (todos os jobs de suíte `pass`, `teto de pulados` `pass`).

AR-4 (teste herda o ambiente do CI): o teste monta o ambiente (`AMBIENTE`, `TMPDIR`, `FORGE_ENTRADA`) e o filho nasce com o SIGINT padrão (`preexec_fn`), sem herdar o SIGINT ignorado de quem roda em segundo plano. AR-5 (`python` sem `-I`): o filho sobe com `python -I`.

Janela de carga: o `cpu.pressure` não existe neste cgroup; `cpu.stat` no início da rodada completa: `usage_usec 17688498740`, `throttled_usec 1917657519`; no fim: `usage_usec 18499351759`, `throttled_usec 1980327415`. A prova que decide o PR é a do CI.

## Parecer
Aprovado. O teste novo cai na base e passa no head, os dois mutantes morrem, SIGTERM e SIGHUP seguem iguais e o CI do 57725de7 está verde fora os checks que esperam o parecer.
