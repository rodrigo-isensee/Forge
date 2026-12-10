---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-apoio-cpu-periodo-zero
commit: ee6f1eb75938270fea83745790317577d31a0c3b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 (E1.838, cpu.max com período 0 ou malformado)

- ci: ee6f1eb75938270fea83745790317577d31a0c3b verde

Leitura de `gh pr checks 1296`: todos os checks do head passam, suíte 1/10 a 10/10 incluída, fora `bateria (pareceres)`, `bateria` e `catraca` (PARECER-LE-O-CI), que esperam este parecer; o `bateria (espera parecer)` fica pendente por isso.

Escopo do diff (399f3d81..ee6f1eb7): `bin/forge_apoio_testes.py` (`limites_do_cgroup` lê `cpu.max` com os dois campos inteiros e só aceita ambos positivos), `bin/forge-testes` (mapa leva `test_apoio_testes_cgroup`), `tests/test_testes_tocados.py` (asserção do mapa), teste novo, spec de mutantes, fragmento de changelog. Nenhuma outra guarda mudou.

## Achados

## Critério → teste → resultado
Não há `docs/ux` nem `CA-n` para correção sem especificação nova; as obrigações são as do pedido E1.838 (APOIO-TESTES-CPU-MAX-PERIODO-ZERO), nomeadas no docstring do teste.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| período 0 não derruba a leitura (None) | `test_periodo_zero_nao_cai` | período = 0 | passou (cai na base com ZeroDivisionError) |
| período negativo dá None | `test_periodo_negativo_da_none` | logo abaixo de 0 | passou (cai na base) |
| cota 0 dá None | `test_cota_zero_da_none` | cota = 0 | passou (cai na base) |
| cota negativa (`-1`, v1) dá None | `test_cota_negativa_da_none` | cota < 0 | passou (cai na base) |
| cota `max`, vazio, `\n`, um campo só dão None | `test_cota_max_vazio_e_um_campo_dao_none` | vazio, campo faltando, não numérico | passou (já passava na base: regressão guardada) |
| caso normal `200000 100000` dá 2 | `test_caso_normal_da_dois_nucleos` | n/a | passou |
| cota menor que o período dá 1 (piso) | `test_cota_menor_que_o_periodo_da_um_nucleo` | piso do `max(1, …)` | passou |
| sem arquivo dá None | `test_sem_arquivo_da_none` | arquivo ausente | passou |
| mapa leva o teste ao tocar o módulo | `PlanoAfetados` em `tests/test_testes_tocados.py` | n/a | passou no CI do head |

Os cenários de borda do brief "pergunta respondida, outra etapa, subetapa, várias perguntas" não pertencem a este diff (nenhum código de pergunta/etapa muda); as bordas aplicáveis são as da tabela acima.

## Vermelho antes do verde (base 399f3d81, `bin/forge-testes --vermelho 399f3d81 --modulos test_apoio_testes_cgroup`, rc=0)
```
vermelho: base=399f3d816b58 head=ee6f1eb75938 módulos=test_apoio_testes_cgroup (restrito por --modulos)
revertidos à base: bin/forge-testes, bin/forge_apoio_testes.py, changelog.d/v049-apoio-cpu-periodo-zero.md
cota_negativa_da_none · H=ok · B=falha · prova (asserção)
cota_zero_da_none · H=ok · B=falha · prova (asserção)
periodo_negativo_da_none · H=ok · B=falha · prova (asserção)
periodo_zero_nao_cai · H=ok · B=erro · prova (exceção)
contagem: não prova (passa na base)=4; prova (asserção)=3; prova (exceção)=1
```
Os 4 que passam na base são caso normal, piso, sem arquivo e o conjunto max/vazio/um campo: guardam o que já funcionava e não alegam vermelho. Os 8 testes passam no head.

## Mutação no diff
`--cobertura --base 399f3d81`: `coberta · bin/forge_apoio_testes.py:41 · … declarado, não provado`; nenhuma guarda do diff fica sem mutante declarado.

`bin/forge-mutante tests/mutantes/v049-apoio-cpu-periodo-zero.json` não executou: rc=2 "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado" (carga 9 a 10 em 4 CPUs, repetido duas vezes). Sem veredito da ferramenta, não conta como prova. Em substituição, apliquei à mão, numa cópia em `$TMPDIR` com bytecode desligado, as 3 trocas exatas do JSON e rodei o módulo:

| Guarda (bin/forge_apoio_testes.py:41) | Troca | Resultado |
|---|---|---|
| a condição inteira | `if False:` | morreu: periodo_zero (erro) e cota_negativa, cota_zero, periodo_negativo (falha) |
| período não positivo | `or periodo < 0:` | morreu: periodo_zero (erro) |
| cota não positiva | `if cota < 0 or` | morreu: cota_zero (falha) |

Controle sem troca: 8 testes, OK. Os 3 morrem nos testes que o JSON declara. A rodada oficial da ferramenta fica pendente por carga da máquina (não por defeito); o autor ou o portão pode repeti-la com a carga baixa.

## Cenários e resultado real
Leitura do diff: a troca de `split()[:2]` com `int()` em gerador mantém o `except (ValueError, IndexError)`; `max` e vazio levantam ValueError e um campo só levanta ValueError na desestruturação (também coberto). Sem efeito colateral em `livre` e `teto`. Nada de skip. Sem bug aberto.
