---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-brief-pq-literal
commit: 460b5d0fc985f970e200a720b11307dc22c5498f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.870 (PR 1975)

Aprovado, sem achados. A mudança troca o texto das provas que o `brief gerar` escreve e cria a opção `pronto --so-corpo`. Nenhuma recusa saiu do `bin/forge-check`.

Gatilhos: controle do Forge (`bin/forge-check`), comando gerado para o terminal do autor.

- ci: 460b5d0fc985f970e200a720b11307dc22c5498f verde

afrouxamento real: não. Nenhuma função que confere ou recusa perdeu condição, e as provas trocadas seguem no mesmo `pr-texto` e no mesmo pre-push. O rótulo é pedido só porque o `bin/forge-check` é arquivo protegido.

## Achados

## Sondas

## Respostas às perguntas
1. **Nome hostil entra na linha pronta?** Não. A branch só vai à linha depois de `valor_de_shell_seguro` (`bin/forge-check:12369`), e o caminho do corpo passa pela mesma conferência (`:12372`). Se um dos dois falha, a linha da descrição e a dos afetados ficam com os marcadores (`:12383-12386`). O diff não põe o nome do pedido em nenhuma linha nova.
2. **Alguma guarda perdeu condição para caber no teto?** Não. Comparei a árvore sintática da base com a do head, função a função. Mudaram cinco funções e dois textos constantes. Só `pqs_de_pre_envio` perdeu condições: o `or` do marcador e o `if` em linha da nota, os dois absorvidos pelo `if corpo`/`else` com o mesmo resultado. `cmd_pronto` ganhou um `if` e um retorno. As outras três (`montar_brief`, `main`, `executar`) não mudaram em condição nenhuma.
3. **Os mutantes ajustados guardam o mesmo?** Sim, em `tests/mutantes/v048-brief-d2-corpo-literal.json`. Um ainda tira o marcador do corpo e o outro ainda força o ramo do caminho válido (`bin/forge-check:12383-12386`); o teste que os mata é o mesmo. A spec nova do pedido acrescenta a guarda da branch na linha dos afetados. As duas specs estão verdes no CI.
4. **O `--so-corpo` pode passar por portão inteiro?** Não. A saída diz que o resto não foi conferido, e nenhum hook, workflow ou conferência da entrega a lê como prova. Sem corpo ele sai 1; com arquivo ilegível, 2.
5. **A receita dos logs em duas chamadas enfraquece a prova?** Não. A conferência segue exigindo o head entregue na primeira linha e `rc=0` na última (`bin/forge-check:4884-4887`). A primeira chamada recria o arquivo, e log só com o head é recusado.
6. **Testes com valor esperado trocado (aviso da catraca).** São três, em `tests/test_conformidade_verde.py` e `tests/test_pre_envio_brief.py`. Acompanham o texto novo da prova; a recusa da forma com variável e a ausência do nome hostil seguem afirmadas.

## Provas
- Gerador com 35 nomes de branch: 34 fora da forma ficaram com os marcadores. O único aceito, `melhoria/-x`, é inofensivo, porque o hífen fica no meio do caminho. Com cinco pastas pessoais hostis, sempre o marcador.
- Prova da descrição, forma nova e antiga: corpo do PR, 0 nas duas; corpo sem seções, 1 nas duas.
- Testes na cópia de revisão: `tests.test_brief_gerar_pq_literal`, `tests.test_brief_prova_possivel` e `tests.test_pre_envio_brief`, 59 testes, `OK`; `tests.test_conformidade_verde`, `OK`.
- Suíte e mutação: só no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Limite conhecido, já dito no brief gerado: se a branch não existe na cópia, o pre-push sai 0 com `nada a enviar`, o que não vale como prova; antes, isso acontecia sempre que a linha era rodada como estava. Não rodei o pre-push inteiro com a linha nova. Ferramentas: leitura do diff, comparação das árvores sintáticas, as sondas acima e os testes do diff.
