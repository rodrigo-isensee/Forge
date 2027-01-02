---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-suite-processo-morto
commit: 47881b82ba491ff5d493cc5af40b41bef9747950
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052 suite-processo-morto (PR 2109)

## Rodada 2 (E900.1882), delta e31be82c2f9f..47881b82ba49

Aprovado. O bloqueante da rodada 1 está resolvido: o teste do processo órfão mede a vida dos três filhos por trava de arquivo, sem ler `/proc`, e passou 10 vezes em 10 no mesmo ambiente em que antes caía em 3 de 6.

- ci: 47881b82ba491ff5d493cc5af40b41bef9747950 verde

Check-runs do head (run 53262165549): 10 partes da suíte, `mutação (specs do diff)`, instalação, teto de pulados e catraca com sucesso; os pulados são os do push na develop e a cobertura informativa; fica pendente só o status que espera o parecer.

afrouxamento real: não. No delta, a espera de 15 s é a mesma, a exigência passou de um filho morto para os três, e entraram duas pré-condições antes de matar o orquestrador: três filhos marcados depois de prender a trava, e a trava presa. Nenhuma asserção de comportamento saiu, e o script não mudou.

### Bloqueante da rodada 1
| Achado | Situação | Prova |
|---|---|---|
| A1, teste do órfão lia `/proc/<pid>` | resolvido | o diff troca a leitura de `/proc` por trava compartilhada; 10 de 10 verdes com o processo em outro namespace de pid (`os.getpid()` 4, `/proc/self` 1268901) |

### O que foi conferido no delta
- Só `tests/test_suite_paralela.py` mudou (+30 -14). `scripts/suite-paralela.py` e `tests/mutantes/v052-suite-processo-morto.json` são idênticos aos da rodada 1 (`git diff --quiet` com rc 0).
- Não passa sem ver os filhos: exige 3 marcas `preso-*`, gravadas depois do `flock`, e exige que a trava exclusiva falhe antes do `kill`. Nas rodadas, o `pgrep` pelo caminho do QA viu os 3 filhos em todas.
- Não passa por os filhos saírem sozinhos: cada um espera até 60 s, e o teste mata o orquestrador em até 30 s e observa só 15 s.
- Cai com o vigia desligado: pelo registro do CI (job 164944736602), o mutante de `scripts/suite-paralela.py:316` com `if False:`, cujo único teste é este, morreu, sem a marca de erro.
- Não deixa resto: depois de cada uma das 10 rodadas, 0 processos pelo caminho do QA e 0 entradas no `TMPDIR` dado ao teste. O caminho de falha (arquivo de liberação, fim do orquestrador e espera da trava, antes de apagar a pasta) foi conferido pela leitura da ordem das limpezas, sem execução.
- `forge-mutante --cobertura --base e31be82c2f9f1f1d84abfd046f10ec46364830b6`: rc 0.

### Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O teste entregue prova o encerramento do órfão | `Brinquedo.test_orquestrador_morto_encerra_o_processo_orfao` | orquestrador morto por SIGKILL, com `/proc` de outro namespace | passou (10 de 10) |
| O vigia desligado é percebido | o mesmo teste, sob mutação no CI | linha do vigia | passou |

## Sondas
- S5 · teste do órfão 10 vezes no head, no sandbox do agente · espera: 10 verdes e 3 filhos vistos em cada · obtido: 10 verdes, 3 filhos vistos em cada
- S6 · processos e pasta temporária depois de cada rodada · espera: nada sobra · obtido: 0 processos e 0 entradas nas 10

## Carga da janela
`cpu.pressure` não existe aqui. `cpu.stat` no início das 10 rodadas: usage_usec 103039157448, nr_throttled 205678, throttled_usec 71109034625. No fim: usage_usec 103107864616, nr_throttled 205820, throttled_usec 71117894253.

## Não rodado
Suíte completa, módulo inteiro, `forge-testes --vermelho` e mutação local, por ordem do brief. O outro teste novo não mudou no delta, e o vermelho dele na base está na rodada 1.

## Rodada 1 (E900.1868), registro

Sobre e31be82c2f9f1f1d84abfd046f10ec46364830b6, completa, parecer reprovado, 1 bug alto (commit da63234cf7600a11a113221781639203108e5c75). O conserto em `scripts/suite-paralela.py` fazia o prometido: sem ele o teste do mock caía pelo sinal 9, com ele passava, e o filho de um orquestrador morto não sobrava. O teste que deveria provar esse último ponto caía no head fora do CI e podia passar sem olhar o filho. CI do head verde (run 53259612592). Afrouxamento real: não.

### Achado da rodada 1 (resolvido na rodada 2)
A1, bloqueante, `tests/test_suite_paralela.py:1152` de e31be82c: o teste do órfão olhava `/proc/<pid>` do filho; com `/proc` de outro namespace de pid, caía em 3 de 6 rodadas no head e podia passar sem olhar o filho. Pedido: medir a vida do filho por trava `flock` e esperar ele sair antes de apagar a pasta.

### Sondas da rodada 1
| Sonda | Entrada | Esperado | Obtido |
|---|---|---|---|
| S1 | teste do órfão repetido no head, no sandbox do agente | 6 de 6 verdes | 3 de 6 caíram com "o processo órfão seguiu vivo 15 s" |
| S2 | três filhos presos, `/proc/<pid>` lido antes de matar o orquestrador | três vivos | os três como inexistentes |
| S3 | três filhos presos com trava, orquestrador morto por SIGKILL | travas soltas | as três soltas em 0,50 s |
| S4 | a mesma sonda com o vigia desligado na cópia do brinquedo | travas presas | as três presas após 10 s |

### Critério → teste → resultado da rodada 1
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teste que troca `os.getppid` não derruba o processo | `Brinquedo.test_teste_que_troca_o_getppid_nao_derruba_o_processo`, com e sem o conserto | mock por mais de uma volta do vigia | passou |
| O vigia ainda encerra o processo órfão (comportamento) | sonda por trava, com contraprova (S3, S4) | orquestrador morto por SIGKILL | passou |
| O teste entregue prova o encerramento do órfão | `Brinquedo.test_orquestrador_morto_encerra_o_processo_orfao` | ambiente com `/proc` de outro namespace | falhou (A1) |
| O estouro de prazo segue soltando a trava do neto | `PrazoDaParte`, todos os testes da classe | vigia do filho desligado | passou |
| Toda guarda mudada tem mutante | `forge-mutante --cobertura` e registro do CI | linha do vigia | passou |

### Reprodução com e sem o conserto
Script da base (`eac75e14`) posto na cópia do QA, sem commit, e depois restaurado.

- Sem o conserto: `suite-paralela: processo 2 morto pelo sinal 9`, `causa tipo=sinal id=processo-2 sinal=9`, `FAILED (failures=1)`.
- Com o conserto: o mesmo teste passa.

### Vermelho antes do verde
```
vermelho: base=eac75e14aaf8 head=e31be82c2f9f módulos=test_suite_paralela (restrito por --modulos)
revertidos à base: changelog.d/v052-suite-processo-morto.md, scripts/suite-paralela.py
mantidos no HEAD: tests/mutantes/v052-suite-processo-morto.json, tests/test_suite_paralela.py, tests/test_suite_partes.py
tests.test_suite_paralela.Brinquedo.test_orquestrador_morto_encerra_o_processo_orfao · H=ok · B=ok · não prova (passa na base)
tests.test_suite_paralela.Brinquedo.test_teste_que_troca_o_getppid_nao_derruba_o_processo · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=81; prova (asserção)=1
```
Código de saída 0. O teste do órfão passa na base porque a base já tinha o vigia: ele guarda um comportamento mantido, e a prova de que falha sem o vigia é a da mutação.

### Causa do A1
No sandbox do agente o processo tem um número próprio e o `/proc` montado é o de fora. O número do filho, lido em `/proc`, é inexistente ou de outro processo: no primeiro caso o teste passava na hora, no segundo falhava depois de 15 s.

### Mutação, pelo registro do CI
Job 164935429818, `base=eac75e14aaf82d176dc64206c99c7d40d9527dec`: os dois mutantes de `tests/mutantes/v052-suite-processo-morto.json`, na linha 316 do script, morreram.
