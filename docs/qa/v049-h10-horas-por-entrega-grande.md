---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v049-h10-horas-por-entrega-grande
commit: a6bd1c9cafc81e9752cce05832f4646fcb8cc328
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v052, linha `grande:` da entrega em partes (PR 1919, E900.572)

- ci: a6bd1c9cafc81e9752cce05832f4646fcb8cc328 verde

Lido no `gh pr checks 1919` do head: tudo verde, salvo `bateria (espera parecer)`, pendente por esperar este parecer.

afrouxamento real: nenhum. O diff só acrescenta uma linha impressa por `voltas --tempo`; nenhum portão, hook ou condição de recusa muda, e os testes só ganham casos.

## Achados

- A1 (recomendado) bin/forge_voltas.py:236 · `grande:` conta do 1.º movimento da mãe ou de parte (como a `parede` da `entrega:`); o texto da E900.2 diz 1.ª parte. Sonda com a mãe antes das partes: 398,7 em vez de 138,1; nenhum teste separa os dois.

## Por que o achado não bloqueia
A definição que o código segue é a da função de horas já na base (v049 E1.2218: "da mãe ou da parte").

## Critério → teste → resultado
| Critério (E900.2 e brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| linha `grande:` ao lado da meta e do alvo | `test_grande_compara_a_parede_com_a_meta_e_o_alvo_no_limite_e_acima` | 59, 60, 61, 120, 121 min | passou |
| sem medida não diz dentro nem fora | `test_grande_com_parte_aberta_e_nao_medido_e_nao_diz_dentro` | parte aberta | passou |
| linhas existentes não mudam | `test_grande_sai_depois_da_entrega_que_nao_muda_e_so_com_tempo` e comparação base × head abaixo | com e sem `--tempo` | passou |
| cartão sem partes não ganha linha | `test_grande_nao_sai_para_pedido_sem_parte` | sem partes | passou |
| partes agrupadas, até a última na develop | histórico real, conta à mão abaixo | lacuna, 2 partes | passou (ver A1) |

## Cenários e resultado real

Testes à mão (`python3 -m unittest tests.test_voltas tests.test_voltas_entrega_ligacao`): `Ran 58 tests`, `OK (skipped=1)`. Os testes novos do PR estão em `tests/test_voltas.py`.

Vermelho antes do verde (`bin/forge-testes --vermelho 38ac85a --modulos test_voltas`):

```
base=38ac85aab4c31a04c74fadeb08c6117a392c9165 mb=38ac85aab4c31a04c74fadeb08c6117a392c9165 rev=a6bd1c9cafc81e9752cce05832f4646fcb8cc328
test_grande_com_parte_aberta_e_nao_medido_e_nao_diz_dentro · H=ok · B=falha · prova (asserção)
test_grande_compara_a_parede_com_a_meta_e_o_alvo_no_limite_e_acima · H=ok · B=falha · prova (asserção)
test_grande_sai_depois_da_entrega_que_nao_muda_e_so_com_tempo · H=ok · B=falha · prova (asserção)
test_grande_nao_sai_para_pedido_sem_parte · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=48; prova (asserção)=3; pulado=1
```

O teste de "sem partes" passa na base porque guarda a ausência da linha.

Mutação: check-run `mutação (specs do diff) (tests/mutantes/v049-h10-horas-por-entrega-grande.json)` verde no head (job 162116555199). Não rodada à mão, por ordem do brief; o log do CI não foi lido (destino de rede fora da lista). `bin/forge-mutante --cobertura --base 38ac85a` dá as três condições mudadas como cobertas (linhas 238, 239 e 240); a chamada da linha nova, na 387, também tem mutante declarado.

### Entrega em partes do histórico real (só leitura)

A única entrega com cara de parte no histórico é `APRENDIZADO-ERROS`, com movimento só da P2 e da P4. A rodada `voltas --tempo` inteira sobre o histórico real não imprime nenhuma linha `entrega:` nem `grande:`, porque a mãe não tem movimento nem arquivo de pedido. Para medi-la, usei uma cópia do histórico no scratchpad, com um arquivo de pedido vazio para a mãe.

- Linhas do histórico sem alteração: `grande: minutos=nao-medido:parte-sem-movimento:APRENDIZADO-ERROS-P1 meta=120 alvo=60 dentro=- no_alvo=-`. Certo: não há P1.
- Ensaio com os dados reais, só renomeando a P4 para P1: `grande: minutos=138.1 meta=120 alvo=60 dentro=nao no_alvo=nao`. À mão: chegadas em 01/12 às 13:20:35 e 15:38:40, diferença de 2 h 18 min 05 s, 8285 s / 60 = 138,08, arredondado 138,1; acima de 120 e de 60. Confere.
- Base × head sobre o mesmo ensaio: as linhas `resumo:`, `tempo:`, `entrega:` e `total:` saem iguais; a única diferença é a linha `grande:`.
- Sonda do A1: a mesma cópia com um movimento da mãe às 09:00 dá `minutos=398.7` (09:00 a 15:38:40).
