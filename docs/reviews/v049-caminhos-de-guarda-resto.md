---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-caminhos-de-guarda-resto
commit: d2423f9f8bc86d15ae16f3bf73d68d8f9bce28a2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, os caminhos de guarda que faltavam na marca sem guarda (PR 1714)

Escopo: diff `8cf4145d...d2423f9f` (E1.3620, revisto na E1.3801): `bin/forge-changelog`, ADR 0021, `tests/test_changelog_guarda.py`, três specs novas e uma ajustada em `tests/mutantes/` e o fragmento do changelog. Um comportamento, 13 linhas mexidas no código, dentro do teto H1.

## Parecer
Aprovado, sem achados. Faz o que o item pede: os nove caminhos citados nas duas ideias entram na lista, e nome com acento e link no lugar da pasta deixam de escapar.

Respostas pedidas:
- **Tirar só a aspa inicial cobre todo nome que o git devolve entre aspas?** Sim, para esta comparação. O git escapa só o caractere especial, e as entradas da lista são ASCII sem aspas, barra invertida nem controle: num nome citado, o trecho que casa vem literal logo depois da aspa. A aspa final e os escapes ficam depois dele. Nome que começa por aspa de verdade sai com a aspa escapada e não casa por engano. O arquivo exato da lista nunca é citado.
- **Prova por execução.** Sonda em repositório de teste, com `core.quotePath` ausente, ligado e desligado: acento, aspas, barra invertida, tabulação, quebra de linha, controle, espaço, separador de linha Unicode e byte fora do UTF-8 sob caminho de guarda, e dez vizinhos que devem ficar fora. Tudo como esperado, com uma diferença sem efeito: byte fora do UTF-8 com `core.quotePath` desligado dá rc 2, não 1, e a publicação trata os dois como "sem marca" (falha fechada).
- **O ADR 0021 pertence à entrega?** Sim. O item 3 dele escreve a lista por extenso; sem a mudança, a decisão registrada divergiria da constante, e a definição de pronto pede a documentação afetada na mesma entrega. A decisão não muda, só a enumeração, que bate com a constante. O que faltou foi declará-lo na lista de arquivos do brief.
- **As specs vizinhas pertencem?** Sim. As de final `-2` e `-3` existem porque uma spec leva até 8 mutantes, e o item declara 19. A `tests/mutantes/v049-versao-escritor-unico-3.json` acompanha a linha que o diff mudou, como o brief do autor pede (AR-12).
- **afrouxamento real: não.** Nenhuma entrada sai da lista, e a comparação nova aceita tudo o que a antiga aceitava: a aspa retirada não perde caso, porque nenhuma entrada começa por aspa. A marca fica mais difícil de obter. O ajuste na spec antiga troca só o texto procurado; o mutante e o teste dele são os mesmos.

Testes: cada caminho novo tem recusa na `release --sem-guarda`, e há casos de vizinho de nome parecido, caminho comum na mesma pasta, acento, aspas, link e pasta no lugar do arquivo. O teste que percorre os caminhos vigiados da catraca afirma um mínimo de 20 itens e cai se a catraca ganhar um caminho fora da lista. Há um mutante por entrada e por ramo de `e_guarda`.

Verificadores: `python3 -m unittest tests.test_changelog_guarda`: 41 testes OK. Os 124 mutantes declarados sobre `bin/forge-changelog` têm o trecho `de` presente uma única vez no arquivo do head. Suíte e mutação só pelo CI: no head, as dez partes da suíte e as quatro specs do diff passaram; só `bateria (espera parecer)` está pendente.

- ci: d2423f9f8bc86d15ae16f3bf73d68d8f9bce28a2 verde
