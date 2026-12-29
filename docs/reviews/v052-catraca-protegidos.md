---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-protegidos
commit: a2e9c293fc38ea07cb93b4463e71c15ee113bb1d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, lista de arquivos protegidos da catraca, volta 2 (E900.679, PR 1935)

Delta lido: `7e8f2f21cc6223c8babd0f743916d14554b46354..a2e9c293fc38ea07cb93b4463e71c15ee113bb1d`, um commit só, em cinco arquivos do item. O parecer vale para o PR inteiro neste head.

## Parecer
**Aprovado**, sem achados. A lista ganha cinco nomes de módulo e uma pasta de `hooks/`, e nada saiu dela.

afrouxamento real: não. A `PROTEGIDOS` mantém os 20 itens da base, na mesma ordem, e ganha 22; fora essa constante, a árvore de sintaxe de `tests/catraca.py` é igual à da base e à da volta anterior.

- ci: a2e9c293fc38ea07cb93b4463e71c15ee113bb1d verde

Run 52460385766: as 10 partes da suíte, a instalação e a mutação das quatro specs do diff verdes. A suíte e a mutação não foram refeitas aqui.

### A lista
- Entram `hooks/_gh_api`, `hooks/parecer`, `hooks/_comum`, `hooks/_autoria`, `hooks/_maquina` e a pasta `hooks/conformidade/`. Os itens com a extensão continuam na lista.
- A barra no fim de `hooks/conformidade/` é proposital e está comentada: `hooks/conformidade.json` segue com a regra própria.
- Nenhum arquivo versionado passa a ser alcançado por causa desses seis itens. Contra a base, os itens novos alcançam os mesmos 13 arquivos da volta anterior.

### O teste e as specs
- `test_pasta_com_o_nome_do_modulo_pede_o_rotulo` confere pasta e link para os 14 nomes de `bin/` e os cinco de `hooks/`, e a pasta `hooks/conformidade/`.
- Os cinco módulos de `hooks/` estão nos casos de arquivo alterado, apagado, movido e trocado por link. Dois arquivos de `hooks/` fora da lista e a política conferem o lado que segue sem o rótulo.
- A spec 4 tem sete mutantes: um para cada item novo e um para a barra da pasta. Na spec 3, um trecho foi ajustado para tirar juntos os dois itens de `_gh_api`, já que o nome cobre o arquivo.
- São 26 mutantes em quatro specs, até 8 por arquivo, e o trecho de cada um ocorre uma vez só na fonte.
- A classe `ModulosQueDecidemVeredito` foi rodada aqui no head: 5 testes, `OK`.

### A conta do corpo do PR
Confere. Refeita com a lista final e a função da própria catraca, nos merges da develop dos 14 dias até 29/12 01:42 (hora de Brasília): 329 PRs, 74 já pediam o rótulo, 13 passariam a pedir, e os itens de `hooks/` não somam nenhum. Os 22 itens, as 6 linhas (uma só de comentário), os cinco testes e os 26 mutantes citados no corpo também conferem.

### Tamanho e textos
São 6 linhas em `tests/catraca.py`, com um comportamento só. O fragmento e o corpo descrevem o diff.
