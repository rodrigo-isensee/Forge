---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-binario-plugin
commit: 5e6b8797e99fe200f257c3acf322fdaa2b32ab39
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049-parecer-binario-plugin (PR 1620, E1.3078, HOOK-PARECER-SEM-BINARIO-DO-PLUGIN)

- ci: 5e6b8797e99fe200f257c3acf322fdaa2b32ab39 verde

`gh pr checks 1620` no head: bateria (pareceres, passos, python 3.14, verificações longas), suíte 1/10 a 10/10, teto de pulados, instalação, mutação (lista das specs e as 5 specs do diff) e a conferência da catraca, todos verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, como o brief prevê. Run 50640524939, `headSha` igual ao `commit:`.

## Escopo e obrigações
Fonte: o corpo do PR (o pedido pede correção, sem especificação UX nem `CA-n`). Obrigações lidas do corpo: (O1) a recusa por prazo de `gh pr create`, `gh pr ready` e `gh pr merge` diz o comando com o `forge-check` do plugin, inteiro; (O2) a recusa e o motivo não mudam (saída 2); (O3) heredoc pendente segue igual; (O4) sem contorno próprio segue o do teto; (O5) a medida do corpus dos hooks fica na alçada de +0,5%.

## Afrouxamento
Não há afrouxamento real. Os 2 `assertIn` trocados (`test_pr_hook_prazo`, `test_pr_hook_rapido`) ficaram mais estritos: exigem o comando inteiro com o binário do plugin, e o texto antigo era o defeito. Os 3 `de` realinhados de specs de mutantes antigas trocam a mesma condição semântica na linha nova. A recusa segue com saída 2 e o mesmo motivo. Nada mudou em `tests/config.json`.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O1 | `test_hook_parecer_binario.ContornoComOBinarioDoPlugin.test_cita_o_forge_check_do_plugin_inteiro_depois_do_corte` | raiz do plugin de 150+ caracteres, com espaço e caractere bidirecional; passa do corte de 200 | passou (vermelho na base) |
| O1 | `...test_sem_a_variavel_usa_a_raiz_dos_hooks` | variável vazia | passou |
| O1 | `...test_sem_a_base_local_diz_o_marcador_da_base` | sem base local | passou |
| O1, O2 | `test_pr_hook_prazo` (2 `assertIn`), `test_pr_hook_rapido.AtalhoDoReadyEDoMerge.test_head_diferente_com_prazo_vencido_recusa_e_diz_o_comando` | saída 2 e o motivo até `Corrigir:` | passou (este, vermelho na base) |
| O1 | `ContornoNaCauda.test_contorno_longo_inteiro_com_o_espaco_normalizado` | 300+ caracteres, quebra de linha | passou |
| O3 | `ContornoNaCauda.test_heredoc_pendente_ignora_o_contorno` | corpos pendentes | passou |
| O4 | `ContornoNaCauda.test_sem_contorno_segue_o_do_teto` | contorno vazio | passou |
| O5 | `tests/provas/v0479-corpus-custo.md` e `MEDIDA_DO_CORPUS` | +672 passos, +0,451% sobre 7150166 | CI verde nas 10 partes |

## Vermelho antes do verde
`bin/forge-testes --vermelho 465c89297258abf964f30b57b2d3ca5fabf12d65 --modulos test_hook_parecer_binario,test_pr_hook_prazo,test_pr_hook_rapido`, rc=0 (4m21s). Fim da saída (as primeiras linhas, com `vermelho: base=… head=…`, ficaram fora da captura): `contagem: não prova (passa na base)=61; prova (asserção)=6`; o teste que cai na base e passa no head: `test_head_diferente_com_prazo_vencido_recusa_e_diz_o_comando · H=ok · B=falha · prova (asserção)`. Nenhum teste cai no head (rc=0 exige).

## Mutação
Local recusada: `forge-mutante` saiu 2, "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75" (a pasta do semáforo não grava no sandbox). Pela ordem do dono, vale a mutação do CI no mesmo sha: `mutação (specs do diff)` verde para `v049-parecer-binario-plugin.json` (58s) e `v049-parecer-binario-plugin-2.json` (30s), mais as 3 specs realinhadas, e `mutação (lista das specs)` verde. A lista cobre 1 mutante por operando ou condição mudada (9 mutantes: heredoc, normalização, invisíveis, contorno vazio, cauda, `CLAUDE_PLUGIN_ROOT` com e sem raiz, base) contra as 3 linhas de guarda de `hooks/_comum.py` e as 2 de `hooks/parecer.py`; sem linha de guarda sem mutante.

## Janela de carga
cgroup sem `cpu.pressure`; `cpu.stat` no início do vermelho: `nr_throttled 131194`, `throttled_usec 42027916489`; no fim: `nr_throttled 133559`, `throttled_usec 42911592710` (rodada em máquina compartilhada e estrangulada). O veredito deste parecer não depende de tempo medido: é o de asserção.

## Bordas lidas no diff, sem achado
- Injeção pelo texto: branch e base passam por `shlex.quote`; a raiz do plugin também; a normalização de espaço e a retirada de caractere invisível só mudam o texto de aviso, nunca executam.
- Raiz do plugin com caractere invisível perde o caractere no texto (teste fixa isso): o comando citado pode divergir de um caminho absurdo, sem risco de execução e fora de uso real.

## Observação
Sem `docs/ux/` nem contrato de API para este pedido; acessibilidade e E2E não se aplicam (hook de linha de comando).
