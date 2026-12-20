---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-binario-plugin
commit: 41437597f5597b99fff9c1b0b183a8be1e6051ee
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049-parecer-binario-plugin (PR 1620, E1.3078, HOOK-PARECER-SEM-BINARIO-DO-PLUGIN)

- ci: 41437597f5597b99fff9c1b0b183a8be1e6051ee verde

1.ª rodada, `gh pr checks 1620` no head 5e6b8797: bateria (pareceres, passos, python 3.14, verificações longas), suíte 1/10 a 10/10, teto de pulados, instalação, mutação (lista das specs e as 5 specs do diff) e a conferência da catraca, todos verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, como o brief prevê. Run 50640524939, `headSha` igual ao `commit:` (parecer anterior, no head 5e6b8797).

**Volta (E1.3110), delta 39fc7d2c..41437597** (`forge-check parecer delta`: `hooks/parecer.py`, 3 testes, 2 specs de mutantes, apoio de custo, changelog). `gh pr checks 1620` no head 41437597: run 50653405858 (`headSha` igual): bateria (pareceres, passos, python 3.14, verificações longas), suíte 1/10 a 10/10, teto de pulados, instalação e mutação (lista das specs e as 5 specs do diff, entre elas as duas deste pedido) verdes. Pendente: `bateria (espera parecer)`. Vermelho: `catraca` e `catraca (conferência)` (a família `catraca`, fora da conta do brief): a conferência recusa o valor esperado trocado em 2 testes depois da versão aprovada e pede o rótulo `afrouxa-regra` do dono para `hooks/parecer.py` e `hooks/_comum.py` (ADR 0008); a leitura dos 2 testes está na seção da volta, abaixo.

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

## Volta E1.3110 (delta 39fc7d2c..41437597)
Obrigação nova (A1 da segurança e do review): o comando da recusa, colado no shell, não pode redirecionar. Com um pedido só na branch o comando sai com ele citado; nos outros casos, `PEDIDO` e `BASE`, sem `<>`.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| comando colado roda certo | `ContornoComOBinarioDoPlugin.test_comando_colado_numa_pasta_com_arquivo_pedido_nao_redireciona` | pasta com arquivo `pedido`; nenhum arquivo `--ref` criado | passou; vermelho no 5e6b8797 (H=ok, B=falha) |
| pedido único citado | `test_cita_o_forge_check_do_plugin_inteiro_depois_do_corte`, `test_sem_a_variavel_usa_a_raiz_dos_hooks`, `test_sem_a_base_local_diz_o_marcador_da_base` | 1 pedido; sem base | passaram; vermelho na base |
| 2 pedidos: marcador `PEDIDO` | `test_dois_pedidos_na_branch_diz_o_marcador_do_pedido` | 2 pedidos | passou; vermelho na base |
| merge sem resultado: sem contorno | `test_merge_sem_resultado_gravado_nao_monta_contorno` | sem o motivo do prazo | passou; igual na base (guarda de M12) |

**Vermelho** (rodado por mim): `bin/forge-testes --vermelho 5e6b8797e99fe200f257c3acf322fdaa2b32ab39 --modulos test_hook_parecer_binario`, rc=0 (97 s). `vermelho: base=5e6b8797e99f head=41437597f559 módulos=test_hook_parecer_binario`; revertidos à base `hooks/parecer.py` entre outros; `contagem: não prova (passa na base)=4; prova (asserção)=5`; o do comando colado: `H=ok · B=falha · prova (asserção)`. Os 4 que passam na base são de comportamento antigo mantido (heredoc, cauda, teto) e o do merge, guardado por M12.

**Mutação**: M10 (`== 1` para `>= 1`), M11 (`if motivo and False`) e M12 (sem `motivo`) cobrem as 3 condições da linha nova de `hooks/parecer.py`, cada um com um teste que deve cair; sem linha de guarda sem mutante. Local: `forge-mutante` das 2 specs com `--base 5e6b8797e99f` saiu rc=2 pelo semáforo ("load1/nproc 1.00 no teto 0.75"; o sandbox não grava a pasta do semáforo), sem veredito. Vale a mutação do CI no mesmo sha, por ordem do dono: `mutação (specs do diff)` verde para as duas specs deste pedido (59 s e 1m8s) e `mutação (lista das specs)` verde. A contagem 41 de 41 não li (o log do job fica fora da rede do sandbox); o job verde exige saída 0, isto é, nenhum sobrevivente.

**Afrouxamento**: não há afrouxamento real. Os 2 esperados trocados passaram de `pr <pedido>` para `pr p1` em `tests/test_pr_hook_prazo.py` e `tests/test_pr_hook_rapido.py`: o valor novo é mais estrito (o pedido real da branch, que o teste monta como `p1`, no lugar do marcador que o shell lê como redirecionamento) e a recusa segue com saída 2 e o mesmo motivo. A catraca barra o valor trocado depois da aprovação por regra de máquina; a saída é o rótulo do dono, que `hooks/parecer.py` já pedia. Nada em `tests/config.json`.

**Janela de carga**: sem `cpu.pressure`; `cpu.stat` no início: `nr_throttled 168374`, `throttled_usec 51290828715`; no fim: `nr_throttled 169077`, `throttled_usec 51401324003`. Um módulo por vez (ordem do dono). Veredito por asserção, sem depender de tempo.

**Bordas do delta, sem achado**: o pedido e a branch passam por `shlex.quote`; `PEDIDO` e `BASE` são palavras comuns, e o teste com shell real prova que nada redireciona.

## Observação
Sem `docs/ux/` nem contrato de API para este pedido; acessibilidade e E2E não se aplicam (hook de linha de comando).
