---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-brief-pq-literal
commit: 460b5d0fc985f970e200a720b11307dc22c5498f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, provas do brief prontas para rodar (PR 1975, E900.868)

- ci: 460b5d0fc985f970e200a720b11307dc22c5498f verde

Diff lido: `b88c0fe3ab3b32668fce1c8354b9e5cf67cea1b9...460b5d0fc985f970e200a720b11307dc22c5498f`, 10 arquivos. No CI do head, a suíte e a mutação das duas specs do diff estão verdes.

## Parecer
**Aprovado**, sem achados. As provas do brief gerado rodam como estão escritas, e nenhuma saiu nem ficou mais fraca.

afrouxamento real: não. A prova da descrição do PR roda o mesmo `pr-texto` da catraca e soma o teto de tamanho; a dos afetados é o mesmo comando, que agora recebe a linha das refs; a receita dos logs grava o mesmo `head=` e o mesmo `rc=`, lidos pela mesma função, que não mudou. O `pronto` sem a opção nova segue igual, e nenhum hook, regra ou passo do CI foi tocado.

### Valores esperados que mudaram nos testes
| Teste | O que mudou | Exige |
|---|---|---|
| `tests/test_pre_envio_brief.py`, descrição do PR | o comando esperado passa a ser o `pronto --so-corpo` com o caminho literal, ainda comparado inteiro, entre crases | o mesmo |
| `tests/test_pre_envio_brief.py`, branch fora da forma | o marcador do corpo aparece no comando novo; seguem o PREENCHER e a ausência do texto perigoso | o mesmo |
| `tests/test_pre_envio_brief.py`, afetados | o trecho esperado começa no `|`, porque há um comando antes dele | o mesmo, com o teste novo: ele separa o comando no `|`, compara a segunda parte inteira e roda a primeira num repositório |
| `tests/test_conformidade_verde.py`, comando aceito | o comando gerado precisa trazer `--corpo` com o caminho literal e passar pelo hook | o mesmo |
| `tests/test_conformidade_verde.py`, comando recusado | a sonda era derivada do comando gerado e virou a forma antiga, por extenso | o mesmo do hook, que continua obrigado a recusar; que o gerador não emita variável é conferido no teste novo, em cinco etapas, no Forge e fora dele |
| `tests/test_brief_prova_possivel.py`, receita dos logs | duas chamadas em vez de uma, e um caso a mais: comando composto cujo último passo falha | mais |

### Linha das refs no pre-push
Rodei o comando do brief num repositório de teste, com o `.githooks/pre-push` do head e um `forge-testes` falso que imprime os caminhos recebidos:

| Situação | Caminhos entregues aos testes |
|---|---|
| branch nova, dois commits | os dois arquivos da branch |
| branch já enviada, mesmo head | os mesmos dois |
| branch já enviada, um commit a mais | os três |
| hook sem linha no stdin, como antes | nenhum: saída 0 com `nada a enviar` |

Os zeros no sha remoto não estreitam a base: os testes saem do ponto comum com a `origin/develop`, e a varredura de segredo olha a branch inteira. A linha não prova que o envio é fast-forward; isso continua no `git push` de verdade, que passa o sha real.

### Descrição do PR
O `pronto --so-corpo` saiu 0 no corpo deste PR e 1 num corpo sem as seções, com as mesmas duas violações que a forma antiga imprime.

### Briefs já selados
A conferência de um brief selado antes da mudança dá `resultado: aprovado` com o código do head e com a versão instalada, no mesmo hash. A leitura dos logs não mudou, então log gravado pela receita antiga continua aceito.

### Receitas das stacks
`stacks/python/pronto.md` e `stacks/node-react/pronto.md` usam só `git log`, parênteses e redirecionamento, sem comando nem caminho próprio do Forge. O teste novo passa a mesma receita pelo hook no ambiente de projeto.

### Limites conhecidos, sem ação
- A receita do código de saída grava 0 ou 1: um comando que sai 2 ou 3 fica como `rc=1`. O erro é para o lado seguro, e a saída do comando está no mesmo log.
- Não rodei a suíte nem a mutação localmente; valem as do CI. Do `tests/test_conformidade_verde.py`, rodei a classe tocada. Com os outros três módulos do brief: 60 testes, verdes.
