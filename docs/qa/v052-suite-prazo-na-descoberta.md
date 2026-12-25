---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-suite-prazo-na-descoberta
commit: caf09d954e2be2b8d09bc3cc3c31d75700a2475f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052 E900.341 (PR 1781)

- ci: caf09d954e2be2b8d09bc3cc3c31d75700a2475f verde

Rodada 51860946024: tudo verde, fora o check que espera os pareceres; a mutação das specs do diff passou.

Aprovado. O achado A1 do parecer anterior (commit 4f1d51fcb) está fechado. O delta `4f1d51fcb..caf09d954`, no domínio do QA, é um teste e um mutante; o código de produção não mudou e o que já foi aprovado segue valendo.

Afrouxamento real: não. O delta só acrescenta teste e mutante; na comparação com a develop, o prazo passa a cobrir também a descoberta e nenhum teste nem regra saiu.

## A1: perguntas do brief
- **Cai sem a linha e passa com ela:** sim. Teste `test_a_parte_espera_o_alarme_que_disparou_e_a_causa_leva_o_arquivo`.
- **O mutante é dessa linha:** sim. Troca `alarme.join()` por `pass` em `scripts/suite-partes.py` (trecho único no arquivo) e aponta só esse teste.
- **Depende de corrida:** com a linha, o processo principal espera o alarme, que encerra o processo; a ordem não decide o resultado. Sobram duas margens de tempo: a descoberta precisa chegar ao import dentro dos 6 s, e sem a linha a execução precisa terminar dentro dos 3 s de atraso injetado (senão o teste passaria sobre o código errado; não daria falso vermelho). Nenhuma falhou nas repetições abaixo, inclusive em 1 CPU.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A parte espera o alarme disparado e a causa leva o arquivo | o teste novo e o mutante novo da spec | encerramento do alarme atrasado | passou |

## Cenários e resultado real

| Cenário | Resultado |
|---|---|
| teste novo no head, 8 rodadas | 8 `OK`, cerca de 9 s cada |
| teste novo no head, `taskset -c 0`, 5 rodadas | 5 `OK` |
| cópia descartável sem a linha, 8 rodadas | 8 `FAILED`; anotação com `em curso: nenhuma unidade` |
| cópia sem a linha, `taskset -c 0`, 3 rodadas | 3 `FAILED` |

- `forge-testes --vermelho b1176a7f22579c7e301151220ad962e7377037e6 --modulos test_suite_partes` (saída 0):

```
vermelho: base=b1176a7f2257 head=caf09d954e2b módulos=test_suite_partes (restrito por --modulos)
tests.test_suite_partes.PrazoDaParte.test_a_descoberta_conta_no_mesmo_prazo_da_parte · H=ok · B=falha · prova (asserção)
tests.test_suite_partes.PrazoDaParte.test_a_parte_espera_o_alarme_que_disparou_e_a_causa_leva_o_arquivo · H=ok · B=falha · prova (asserção)
tests.test_suite_partes.PrazoDaParte.test_modulo_preso_no_import_estoura_na_descoberta_e_e_nomeado · H=ok · B=falha · prova (asserção)
tests.test_suite_partes.PrazoDaParte.test_o_arquivo_em_importacao_so_sai_no_alfabeto_seguro · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=74; prova (API ausente)=1; prova (asserção)=3
```

- `forge-mutante tests/mutantes/v052-suite-prazo-na-descoberta.json --base 4f1d51fcbc5e1f20e6babb41359cd7c1573df0e7` local: não rodou (`CPU estrangulada no cgroup. Nada foi executado`); imprimiu `base=4f1d51fcbc5e1f20e6babb41359cd7c1573df0e7`. Vale o check `mutação (specs do diff)` da rodada 51860946024 no mesmo head, além da cópia sem a linha acima.
