---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-recusa-legivel
commit: 023a9240d374809ea7484e4a4290291679831aec
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052 (E900.1595, PR 2071, recusa legível, coluna escapada, pasta dos pedidos e trava relida), 1.ª rodada

- ci: 023a9240d374809ea7484e4a4290291679831aec verde

afrouxamento real: não. Nenhuma conferência saiu nem mudou de código; a da trava é uma parada a mais, e o filtro do aviso passa a esconder menos linhas do que antes.

## Gatilhos
Gatilhos: trava por PR que protege a junção, saída de dado lido do quadro para o terminal, specs de mutação de guarda.

## Achados
- A1 (recomendado) bin/forge-fechar:3646 · não explorável: no PR em rascunho, o `gh pr ready` sai antes da releitura da trava (linha 3657). Com a trava já trocada, a rodada para sem juntar, mas o PR fica pronto e a mensagem não diz isso. Correção: conferir a trava também antes do ready.
- A2 (recomendado) bin/forge-fechar:1648 · não explorável: o escape da coluna deixa passar caractere de formato invisível (U+202E, U+200B), que o forge-check já escapa em `nome_seguro`. Só confunde a leitura da linha; não há comando nem controle do terminal. Correção: escapar também essa categoria.

## Sondas

## Detalhe dos achados
Lido: o diff contra a base 987e0162, a trava inteira (`bin/forge-fechar:2939-3018`), a saída que a solta (`:777-799`), o passo 6 (`:3615-3686`), os dois recomeços (`:1910-1981`), a promoção (`:2484-2505`) e a leitura dos pedidos no `forge-check`.

1. **A parada vem antes da junção.** Troquei a trava na última leitura antes dela, com repositório, trava e `gh` descartáveis. Arquivo de outra sessão, link para ele, link quebrado, link para si mesmo, pasta, arquivo vazio, linha a mais, byte nulo, caractere de controle e marca de já juntado: código 1, nenhuma junção, nenhuma escrita no servidor depois da troca. No recomeço, trocada ou apagada, o código 1 chega à primeira rodada. O conteúdo da trava não é impresso nessa parada.
2. **Link para uma cópia idêntica passa, e fila nomeada no lugar do arquivo prende a rodada sem juntar.** A pasta é do próprio usuário, com modo 700: quem consegue pôr isso ali já pode apagar a trava. Sem achado.
3. **Caminhos que juntam.** O passo 6 é o único que usa a trava por PR, e a conferência é o último passo antes do pedido de junção. A promoção para a homolog junta por outro caminho, que nunca teve essa trava, e fica igual à base. O PR já juntado por outra sessão segue para a limpeza.
4. **Antes da releitura ainda há efeito no servidor** (A1): o pronto do rascunho. Na sonda com rascunho houve um `gh pr ready`, nenhuma junção e código 1. Severidade baixa, esforço P, dono: `devops-engineer`. O efeito é reversível, e a outra sessão faria o mesmo.
5. **Saída no terminal.** ESC, BEL, retorno, quebra, DEL, C1 e U+2028 saem escapados em três localidades; crase, `$(...)` e ponto e vírgula saem neutralizados, e colar a linha não roda nada. Tirar o escape do espaço não abre aspas nem comando. Resta o A2 (severidade informativa, esforço P, dono: `devops-engineer`), visto no ensaio e depois do movimento.
6. **Recusa no recomeço.** O filtro lê bytes e tira só a linha de aviso. Uma recusa com o mesmo texto aparece, e as violações vão por outra saída, que ele não toca. O texto do `forge-check` passa como veio, igual à primeira rodada. As duas variáveis do processo em fundo nascem vazias antes de qualquer uso.
7. **A pasta pedida não troca quem decide.** `tirar_as_corrigidas` só cala um aviso e poupa uma busca; quem aprova segue sendo o `forge-check pr`, que recusa pasta fora das permitidas (conferido com uma pasta de fora).
8. **A corrida que resta** está descrita no PR na medida certa: é curta, pede duas sessões do mesmo usuário e não ajuda um terceiro. O pedido de junção segue preso ao head conferido, e o PR já juntado não se junta de novo.

Provas: `tests.test_fechar_recusa_legivel`, `tests.test_fechar_trava_pr` e `tests.test_fechar_recomeco_aviso` rodados aqui, 36 testes, verdes. Suíte (10 partes), teto de pulados, instalação, catraca e as três pernas de mutação pelo CI do head, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, sondas em pasta de rascunho, os testes que o diff toca e os checks do PR. Mutação não rodada localmente: vale a do CI no mesmo head. Nenhuma trava real foi lida nem alterada.
