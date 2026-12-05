---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-semaforo-real
commit: a0dbd86da9d12627099e718eb95d1d32cd4c5df6
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (E1.549, PR 1252, MUTANTE-SEMAFORO-MEDIDA-NAO-CONFIAVEL)

Diff `d2dd4dd2..a0dbd86d` lido: `bin/forge-mutante` (`folga_real_do_cgroup` nova; `teto_sem_vez` usa a folga e a recusa diz a causa), `tests/test_forge_mutante_teto.py` (4 testes novos), spec `tests/mutantes/v049-mutante-semaforo-real.json` (M1 a M6), fragmento de changelog. Nenhum mutante rodado nesta máquina (a mutação é do CI); rodadas locais com `FORGE_SUITE_PROCS=1`.

- ci: a0dbd86da9d12627099e718eb95d1d32cd4c5df6 verde

(`gh pr checks 1252`: as 10 partes da suíte, `bateria (pareceres)`, `(passos)`, `(python 3.14)`, `(verificações longas)` e a instalação passaram; `catraca` e `bateria (suíte verde, falta parecer)` não valem, ficam à espera dos pareceres.)

## Achados
- A1 (bloqueante) bin/forge-mutante:1295 · condição mudada `FORGE_CGROUP or padrao` sem mutante declarado: `--cobertura --base d2dd4dd2` a lista como "sem mutante"; a troca é matável pelo teste da API (padrao="/nao/existe")
- A2 (bloqueante) bin/forge-mutante:1299 · condição mudada `len(c) == 2 and c[0] in (anon, kernel)` sem mutante nem equivalente declarado na spec M1-M6; declarar o mutante ou a equivalência justificada

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cache de arquivo não conta como uso (memory.current no limite, folga real 7 GB) | `test_cache_de_arquivo_nao_conta_como_uso` (3 leituras) | file alto, anon+kernel baixo | passou |
| Apertado de verdade recusa, com a causa, valor, fonte e mínimo | `test_anon_mais_kernel_apertado_recusa_com_a_causa` | 1,5 GB < mínimo 3,0; só a memória na causa | passou |
| Sem o campo `kernel` no memory.stat vale a medida do hook | `test_sem_kernel_no_stat_vale_a_medida_do_hook` | campo ausente | passou |
| /proc simulado não lê o cgroup real; FORGE_CGROUP lê o simulado | `FolgaRealSemCgroupReal.test_proc_simulado_nao_le_o_cgroup_real` | isolamento do teste | passou |

## Cenários e resultado real
Módulo no HEAD: `cd tests && python3 -m unittest test_forge_mutante_teto`: 9 testes, OK.

Vermelho antes do verde, `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho d2dd4dd2aa753376e541534133faf54992af75fc --modulos test_forge_mutante_teto`:
```
vermelho: base=d2dd4dd2aa75 head=a0dbd86da9d1 módulos=test_forge_mutante_teto (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-semaforo-real.md
mantidos no HEAD: tests/mutantes/v049-mutante-semaforo-real.json, tests/test_forge_mutante_teto.py
...FolgaRealSemCgroupReal.test_proc_simulado_nao_le_o_cgroup_real · H=ok · B=erro · prova (API ausente)
...TetoSemAVez.test_anon_mais_kernel_apertado_recusa_com_a_causa · H=ok · B=falha · prova (asserção)
...TetoSemAVez.test_cache_de_arquivo_nao_conta_como_uso · H=ok · B=falha · prova (asserção)
...TetoSemAVez.test_sem_kernel_no_stat_vale_a_medida_do_hook · H=ok · B=falha · prova (asserção)
(5 testes antigos: não prova, passam na base, como esperado)
contagem: não prova (passa na base)=5; prova (API ausente)=1; prova (asserção)=3
```

Bordas de `folga_real_do_cgroup` chamadas direto (sem FORGE_*): memory.max `max` -> None; memory.stat sem `anon` -> None; limite menor que anon+kernel -> 0.0 (sem negativo); limite 5 GiB, uso 2 GiB -> 3.0 (no mínimo, não recusa); arquivos vazios, número inválido ou pasta ausente -> None. Todas caem na medida do hook, sem exceção.

Cobertura das linhas mudadas, `bin/forge-mutante --cobertura --base d2dd4dd2`: 1293 (M1), 1324 (M4), 1325 (M3), 1328 (M5), 1329 (M6) cobertas; 1295 e 1299 sem mutante (A1, A2). Mutantes não rodados aqui.
