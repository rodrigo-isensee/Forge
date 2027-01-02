---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-objeto-original
commit: 3e9e9c17e0d307363e3b2530ffdf9cccee14ee59
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, o hook lê a lista fechada no objeto original (PR 2112)

Etapa E900.1897, sobre o item E900.1878. Lidos: o diff inteiro contra a `develop` em 73da3e8b14faaad6b76ac9030323d7b46aada04c, a função `lista_fechada` e a função `git` comum do `bin/forge-check`.

## Achados
- A1 (recomendado) tests/test_hook_objeto_original.py:45 · o teste do enxerto passa também com o hook anterior (executado): o enxerto muda os pais do commit, não a árvore que a consulta lê. Ele não prova a mudança; o texto do PR o cita como caso que passou a recusar. Corrigir o texto do PR e dizer no teste que é só regressão.

## O que foi conferido
- **Mesma constante, sem segunda lista:** o conserto soma `parecer.SEM_SUBSTITUICAO`, a que `hooks/parecer.py` já usa nas leituras da promoção. Nenhum valor foi copiado.
- **Leituras cobertas:** a lista fechada é decidida num lugar só do hook, `lista_fechada`, que consulta dois refs (a `develop` do `origin` na cópia e o `HEAD`) na mesma chamada. As duas recebem o ambiente novo.
- **Leituras que ficaram de fora, por não decidirem a lista:** a configuração de alias e os arquivos do índice não leem commit nem árvore; a consulta de branch remota que contém o `HEAD` lê o histórico, mas só decide a confirmação de outro comando. A raiz da cópia vem do disco, não do git.
- **O ambiente só soma:** as duas variáveis que o hook já fixava seguem com o mesmo valor, e entram mais duas, de nomes diferentes. A função `git` comum aplica esse ambiente depois do filtro das variáveis herdadas, e nada posterior troca essas quatro.
- **Testes:** com o hook novo, os 7 de `tests.test_hook_objeto_original` e `tests.test_hook_conta_por_leitura` e os 13 de `ParecerDeItem` passam. Com o hook da base, os dois testes de objeto trocado falham e o do enxerto passa (A1).
- **Mutação:** o job do CI das specs do diff está verde; a guarda declarada é a soma da constante em `hooks/conformidade.py:376`.
- **Tamanho:** uma linha de código e um comentário; um comportamento só.

## O caso em que a resposta muda de recusa para aceite
afrouxamento real: não

Vale só quando nenhum dos dois refs tem a lista no original e a cópia mostra uma que não existe. A recusa anterior era engano: a regra só vale depois que a lista chega à `develop`, e uma cópia comum do mesmo commit já aceitava a escrita (`test_dorme_sem_a_lista`). Basta a lista existir no original de um dos refs para a recusa valer. A mudança não dispensa portão, não muda a regra e não altera a conferência da publicação, que lê a `develop` do remoto. Não bloqueia.

No sentido contrário, a resposta fica mais firme: a lista que existe no original passa a valer mesmo que a cópia não a mostre.

## Parecer
Aprovado. O conserto é mínimo, usa a fonte única e cobre a única decisão da lista fechada neste hook. O A1 não devolve o item. O rótulo pedido pela catraca vem do arquivo protegido e é do dono.

- ci: 3e9e9c17e0d307363e3b2530ffdf9cccee14ee59 verde
