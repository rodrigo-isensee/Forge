---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-tmp-pack-base
commit: ae1269f638052dc413f3d045719ab077ac95f759
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049 (E1.4119, PR 1835, etapa E1.4117)

## Achados
- A1 (recomendado) bin/forge-copia:2136 · o nome da trava é montado aqui e na linha 2339, e os testes criam a trava à mão: se um lado mudar o nome, a limpeza deixa de excluir a atualização e nenhum teste do módulo novo acusa. Um teste com o `base_de_objetos` real, ou o nome numa função só.
- A2 (recomendado) tests/mutantes/v049-copia-tira-tmp-pack-2.json:1 · segue com 13 mutantes, acima dos 8 por arquivo da prática do time; o review do PR 1834 pediu dividir quando a spec fosse tocada de novo. O CI a rodou inteira.

## Parecer
Aprovado. O diff faz o que a etapa pede, num comportamento só: 55 linhas somadas e 21 tiradas no programa, boa parte por mover o laço.

- **Algo que não é sobra velha do git pode sair da base?** Não. Em pasta descartável, com 14 vizinhos plantados (nome quase igual, índice e objeto temporários, `.keep`, pack de verdade, link físico, link simbólico, pasta, o mesmo nome fora da pasta de packs e na base ainda em criação), saiu só a sobra. Limite conhecido, igual ao do PR 1834: vale o nome exato, então um arquivo comum posto ali à mão com esse nome, velho e fechado, também sairia.
- **Alguma cópia muda de destino?** Não. Com uma cópia que sairia e uma que fica, as linhas e o código de saída foram os mesmos com e sem a base, no `--seco` e no `--apagar`; a sobra da base saiu na mesma passada.
- **O laço movido mudou o corte anterior?** Não. Comparado linha a linha com o da base do PR: mudam só a origem do caminho, que vem por parâmetro, e os dois `continue`, que viraram `return` na função chamada uma vez por pasta.
- **Os 5 mutantes realinhados provam a mesma guarda?** Sim. Guarda, teste e efeito são os mesmos; mudou o recuo, o nome do parâmetro e o `continue`. O trecho de cada um dos 929 mutantes declarados para o programa aparece exatamente uma vez nele.
- **A trava é a mesma?** Sim: mesmo caminho, da mesma função, e o mesmo tipo de bloqueio. Sonda com a trava tomada pela função real (o trabalho do git em si, simulado): com a atualização ou o desligar segurando a trava, a limpeza avisa e a sobra fica; durante a limpeza, a atualização recusa com saída 2.
- **Sem base ou sem trava:** nada é criado nem avisado. A trava é aberta sem criar e sem seguir link.
- **Testes:** os 30 do módulo passaram aqui. A suíte e a mutação são as do CI, com os dois checks de mutação das specs do diff verdes; o log deles não foi lido, porque o sandbox nega o destino.
- **No repositório real, só `--seco`:** código de saída 0 e nenhuma linha de tmp_pack. O apagar numa base real não foi exercitado.

- ci: ae1269f638052dc413f3d045719ab077ac95f759 verde
