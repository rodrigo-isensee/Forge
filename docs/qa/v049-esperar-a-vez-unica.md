---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-a-vez-unica
commit: b4344bc9b4a7d8618b54e24917ee1f23e02a2741
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 esperar a vez única (E1.3080, PR 1622)

- ci: b4344bc9b4a7d8618b54e24917ee1f23e02a2741 verde

Lido em `gh pr checks 1622`: todos os checks do head concluídos e verdes (suíte 1/10 a 10/10 no Python 3.12, instalação, mutação das 3 specs do diff, teto de pulados, catraca de conferência), fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam o parecer. Resta pendente só `bateria (espera parecer)`, que espera este parecer.

## Critério → teste → resultado
O cartão E1.3080 não tem `CA-n`; os critérios são as cláusulas dele.

| Critério (cláusula do cartão) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Uma só função `esperar_a_vez` (medida: de 2 definições nos clientes para 1, a do módulo) | `test_uma_so_definicao_da_espera_nos_bin` | n/a (nenhuma cópia em `forge-mutante` nem `forge-testes`) | passou |
| `forge-testes` chama a função única, cwd no clone | `test_pede_a_vez_pela_funcao_unica_com_o_cwd_no_clone` | plugin e pasta iguais ao clone | passou |
| Espera e aviso iguais: prazo vencido ou falha avisam | `test_prazo_vencido_avisa_e_a_rodada_segue` | prazo vencido; rodada segue (rc 0) | passou |
| Sem a vez por rc do hook segue calado, como antes | `test_rc_do_hook_sem_a_vez_segue_calado` | rc diferente da vez (saiu 3) | passou |
| Dispensa sob envio, hook ausente ou symlink, teto de 300 s: mantidos no módulo | mutantes SR-M3, SR-M4, SR-M6 reapontados; `test_semaforo_rodada` | `FORGE_ENTRADA=push`, symlink, hook ausente, sem teto | passou (CI) |
| Semáforo e espera seguem iguais (`afrouxa: não`) | comparação do diff, abaixo | n/a | confirmado |

## Cenários e resultado real
- Diff lido por inteiro (15 arquivos). A cópia removida de `bin/forge-testes` e a função do módulo têm a mesma lógica: dispensa se `FORGE_ENTRADA=push`, symlink ou hook ausente; `hooks/pesado.py --rodada` com `-s -E`, `stdin` e `stdout` nulos, `timeout` de `FORGE_SEMAFORO_ESPERA_S` (padrão 300); `OSError`, `ValueError` e prazo vencido avisam. O módulo acrescenta só a constante `CAUSA_PRAZO`, que mantém o texto da causa. Sem afrouxamento real: nenhuma guarda sai, nenhum teto sobe, nenhuma exigência cai.
- Equivalência de `pedir_a_vez`: o rc do hook diferente da vez continua calado (o teste do rc 3 cobre). A dispensa e o "pega" também não avisam, como antes.
- A regra do mapa de `bin/forge_semaforo.py` ganhou os testes que carregam o `forge-testes`: o `--afetados` os alcança.
- Carga da janela, lida no cgroup (`cpu.stat`; sem `cpu.pressure` neste kernel): `throttled_usec` 48239356820 no início e 48239448257 no fim da rodada local, sem estrangulamento na janela; `usage_usec` 69527997873 no início e 69529006982 no fim.

### Vermelho antes do verde
`bin/forge-testes --vermelho 465c89297258abf964f30b57b2d3ca5fabf12d65 --modulos test_esperar_a_vez_unica`, rc=0:
```
vermelho: base=465c89297258 head=b4344bc9b4a7 módulos=test_esperar_a_vez_unica (restrito por --modulos)
revertidos à base: bin/forge-testes, bin/forge_semaforo.py, changelog.d/v049-esperar-a-vez-unica.md
tests.test_esperar_a_vez_unica.EsperarAVezUnica.test_pede_a_vez_pela_funcao_unica_com_o_cwd_no_clone · H=ok · B=falha · prova (asserção)
tests.test_esperar_a_vez_unica.EsperarAVezUnica.test_prazo_vencido_avisa_e_a_rodada_segue · H=ok · B=falha · prova (asserção)
tests.test_esperar_a_vez_unica.EsperarAVezUnica.test_rc_do_hook_sem_a_vez_segue_calado · H=ok · B=falha · prova (asserção)
tests.test_esperar_a_vez_unica.EsperarAVezUnica.test_uma_so_definicao_da_espera_nos_bin · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=4
```

### Mutação
- Lista conferida contra o diff: as linhas de guarda mudadas são a chamada da função única e a condição do aviso (`vez.causa == semaforo.CAUSA_PRAZO`); cada uma tem mutante (duas trocas da condição e a troca da chamada). A guarda da cópia apagada está declarada em `isentas` e vive agora em `bin/forge_semaforo.py`, coberta pelos mutantes reapontados da spec do semáforo dos agentes.
- Rodada local de `bin/forge-mutante tests/mutantes/v049-esperar-a-vez-unica.json`: recusada pelo semáforo da máquina, sem executar nada (rc=2; load1/nproc 1.00, teto 0.75; sandbox sem a pasta da máquina). Pela ordem do dono, vale a do CI no mesmo sha: os checks `mutação (specs do diff)` das specs do pedido, do semáforo dos agentes e do teto sem vez passaram no head b4344bc9 (evidência do CI, não rodada local minha).
- Nenhum sobrevivente no CI.

## Afrouxamento
Não há afrouxamento real: o cartão declara `afrouxa: não` e o diff confirma. A medida do cartão se prova pelo teste de definição única.
