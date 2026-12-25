---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-precedencia-local
commit: 6043f70577f8dfde5994b26fc5cc1a7b351167a2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.190 (PR 1760)

Aprovado, sem achados. O diff troca um mutante de `tests/mutantes/v052-arquivar-em-lote.json` por outro mais difícil de matar, na mesma guarda e com o mesmo teste, e soma o fragmento de changelog. O código sob teste não muda.

Gatilhos: nenhum

- ci: 6043f70577f8dfde5994b26fc5cc1a7b351167a2 verde

## Achados

## Sondas

## Respostas às perguntas
1. **A troca tira a prova de alguma guarda?** Não. A guarda é "a branch local vence a da origin" (`bin/forge-check:9995`). O mutante antigo apagava a leitura da local e podia morrer só pelas branches que existem apenas no local, sem provar a ordem. O novo só muda a resposta quando as duas refs existem e apontam para commits diferentes, e nesse caso o antigo também mudava, para o mesmo valor errado. Logo, a entrada que mata o novo mata o antigo, e a leitura da local continua coberta pelo mesmo teste, que não mudou.
2. **Algum mutante, teste ou limiar saiu?** Não. A spec segue com oito mutantes; só os campos `de` e `para` de um deles mudaram (`tests/mutantes/v052-arquivar-em-lote.json:29-30`). O `testes` dele, os outros sete mutantes, os arquivos de teste e os limiares são os da develop.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Comparado com a develop, a prova ficou mais forte: o mutante novo sobrevive a um teste que não distinga a precedência, e o antigo não.

## Provas
- Tabela das 25 combinações de local e origin (ausente, vazia e três valores), com as três expressões: o novo difere do código em 6, e o antigo difere em todas essas 6.
- `test_mesma_resposta_do_rev_list_de_cada_branch`, sem mutação: `OK` na cópia de revisão. O grafo dele tem uma branch local atrás da `origin` (`tests/test_forge_check_git_em_lote.py:340-341`), o caso que distingue a ordem.
- Mutação da spec e suíte: checks verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a tabela acima e o teste citado pela spec. Suíte e mutação só no CI.
