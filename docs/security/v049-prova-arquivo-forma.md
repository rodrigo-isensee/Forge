---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-prova-arquivo-forma
commit: 3e1f58a8f629b15574c8832ac041db09e250d644
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049, prova de arquivo fora da forma reprova (PR 1829, E1.4066)

Aprovado. A mudança só aperta e não abre caminho novo de leitura fora do repositório. Nenhum bloqueante. Há pontos recomendados de severidade baixa, nenhum criado por este PR; como o repositório é público e eles não estão corrigidos, o detalhe foi só no relatório a quem coordena, e por isso o bloco de achados está vazio.

Gatilhos: controles do Forge (`bin/forge-check`, em `PROTEGIDOS` de `tests/catraca.py`)

- ci: 3e1f58a8f629b15574c8832ac041db09e250d644 verde

Esperam, fora desse verde, só a `bateria` (os pareceres) e a `catraca` (o rótulo do dono).

## Achados

## Sondas

## O que foi conferido
- **Uma leitura só da forma.** O selo (`bin/forge-check:9610`) e a entrega (`bin/forge-check:13338`) usam `caminho_da_prova` (`bin/forge-check:9571`). O que ela não reconhece reprova nos dois lados.
- **Afrouxa controle? Não.** Na base, a forma desconhecida saía sem reprovar; agora reprova. As formas aceitas são as mesmas, menos o caminho vazio, que passou a ser recusado. A leitura do caminho aceito não mudou.
- **Caminho novo de ler fora do repositório? Não.** O selo só analisa o texto, sem tocar o disco. Na entrega, o caminho absoluto ou com til já era lido no disco antes deste PR, só para saber se existe, sem abrir o conteúdo; esse trecho não mudou. O comando da prova não é executado.
- **Brief já selado.** Um brief antigo com a forma recusada reprova na entrega, e a saída é corrigir a linha e selar de novo. Não há como pular a conferência por esse caminho.

## Famílias sondadas
48 comandos e 10 linhas inteiras de prova, num repositório git descartável, cada um passado pelas funções do selo e da entrega.

| Família | Resultado |
|---|---|
| Aspa aberta, caminho vazio entre aspas, dois caminhos no mesmo comando, comentário no fim, negação, colchetes, outro comando, sem crase, crase dupla | o selo e a entrega recusam |
| Aspas certas e espaços a mais | lidos como o caminho certo |
| Relativo com `..`, no começo ou no meio | a entrega reprova |
| Curinga, chaves, variável, ponto e vírgula, vírgula colada, nome com espaço ou quebra de linha | lidos como nome literal; a entrega reprova por não existir |
| Link gravado no commit | conta como arquivo presente, mesmo com o alvo ausente; o git não segue o link para fora do repositório |
| Til e absoluto | só a existência no disco, como na base |
| Sintaxe de revisão do git no lugar do caminho | a entrega reprova |

Limite já declarado no corpo do PR e confirmado aqui: `-f`, `-d` e `-s` conferem só a existência, não o tipo nem o tamanho.

## Provas
- `tests.test_prova_arquivo_forma`: 8 testes, `OK`, na cópia de revisão.
- Suíte e mutação de `tests/mutantes/v049-prova-arquivo-forma.json`: verdes no CI do commit revisado; não repetidas aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a sonda e o teste do PR. Varredura de segredos não rodada à parte: o diff não traz configuração nem credencial.
