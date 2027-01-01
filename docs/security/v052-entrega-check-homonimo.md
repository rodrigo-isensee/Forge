---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-check-homonimo
commit: 9914c9ab48867217a6b628f3f2b9cfbeac3cf711
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, E900.1685 (PR 2084)

Aprovado, sem achado. A conferência da entrega passa a contar o check de outro workflow que usa o nome de um check da fábrica. A mudança só aperta, e o portão do merge responde como antes.

Este é o primeiro parecer de segurança publicado deste PR. Uma análise anterior, no head ceded9973, parou pelo CI vermelho de um teste instável e não deixou parecer. Por isso li o PR inteiro, e não só o delta.

## Gatilhos
Gatilhos: controles do Forge (a conferência da entrega em `bin/forge-check` e o teste dela em `tests/test_catraca.py`).

- ci: 9914c9ab48867217a6b628f3f2b9cfbeac3cf711 verde

## Respostas às perguntas da etapa
| Pergunta | Resposta |
|---|---|
| O programa mudou desde o head anterior? | Não. De ceded9973 ao head, mudam só a docstring de um teste em `tests/test_catraca.py` e o conserto em `tests/test_pre_envio_brief.py`. |
| Os achados anteriores estão fechados? | Não se aplica: não há parecer anterior. |
| O conserto do teste instável esconde algum defeito? | Não achei. Ele tira do texto conferido só a pasta temporária do próprio teste, e a opção `-d2` no comando segue reprovando, com caso novo. |
| Algum controle fica mais fraco? | Não. |

**afrouxamento real: não.** Comparei a base do PR (404b93562) com o head, pela mesma entrada, na conferência da entrega:

| Sonda | Casos | Recusado na base e aceito no head | Recusado só no head |
|---|---|---|---|
| Grade de nome, workflow, resultado e posição do check | 6.551 | 0 | 750 |
| Listas aleatórias com até cinco checks a mais | 30.000 | 0 | 7.993 |

Nas listas aleatórias, toda recusa nova tem um homônimo vermelho, pendente ou cancelado, e a resposta do merge é igual nas 30.000. Com os 31 checks reais deste PR, a entrega cumpre nas duas versões.

## Detalhe da leitura
- **O filtro** (`bin/forge-check:1870`): o nome só sai da conta quando o par `workflow/nome` está na lista da fábrica (`bin/forge-check:13608`). Na grade, com os checks exigidos verdes, só os cinco pares da lista passam com resultado ruim. Workflow ausente, nulo ou de outro tipo conta.
- **Falha fechada:** nome novo na lista de nomes, sem o par, segue contando. O teste `test_cada_nome_tem_um_par_e_o_workflow_existe` prende as duas listas uma à outra.
- **O merge:** as duas chamadas do portão do merge não passam nomes a ignorar, então o trecho novo não age nelas (`bin/forge-check:1850` e `bin/forge-check:1899`).
- **Os pares conferidos neste PR:** `bateria (pareceres)` vem do workflow CI, e os dois status de espera vêm com o workflow vazio. Os checks `bateria` e `catraca` ainda não existem neste head, porque esperam o parecer e o rótulo.
- **O teste instável:** com o nome da pasta fixado no valor que o derrubava, ele falha em ceded9973 e passa no head.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Limite que o PR já declara: um status de commit de outra origem, com o nome exato de um status de espera, também chega sem workflow e fica fora da conta da entrega, como na base. O merge o conta, então ele não libera nada.

Ferramentas: leitura do diff, as sondas locais acima, 53 testes locais verdes (os dois módulos inteiros e a classe alterada do terceiro) e os checks do PR no head. Suíte e mutação só no CI.

Não verificado: a varredura local de segredos, porque a ferramenta não está no ambiente; li o diff e não vi segredo.
