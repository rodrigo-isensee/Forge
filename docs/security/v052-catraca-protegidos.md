---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-protegidos
commit: a2e9c293fc38ea07cb93b4463e71c15ee113bb1d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.680 (PR 1935)

Aprovado: a lista de arquivos protegidos só cresce, em relação à develop e à versão revisada antes. O parecer vale para o PR inteiro no commit acima.

Gatilhos: controles do Forge (`tests/catraca.py`).

- ci: a2e9c293fc38ea07cb93b4463e71c15ee113bb1d verde

## O que foi conferido
1. **O delta.** Um commit sobre a versão aprovada antes (7e8f2f21cc6223c8babd0f743916d14554b46354), em cinco arquivos: a lista, os testes, duas specs de mutação e o fragmento do changelog.
2. **A lista.** São 20 itens na develop e 42 no PR: nenhum sai, entram 22, seis deles neste delta (`tests/catraca.py:53-54`). Nenhum arquivo que existe hoje passa a pedir o rótulo por causa dos seis.
3. **Módulos de `hooks/`.** Os nomes `_gh_api`, `parecer`, `_comum`, `_autoria` e `_maquina` valem para arquivo, pasta e link. Entra também a pasta `hooks/conformidade/`. Mudar o conteúdo, mudar só o modo ou apagar um dos seis arquivos `.py` pede o rótulo.
4. **A política.** `hooks/conformidade.json` segue com a regra própria, e um teste e um mutante guardam essa separação.
5. **O modo de comparar.** A função que decide (`tests/catraca.py:1313-1316`) não mudou.

## Há afrouxamento real de controle?
**afrouxamento real: não.** O diff só acrescenta textos a uma constante em que mais itens é mais estrito. Nenhuma função, condição ou asserção da develop mudou, e a própria catraca classifica a mudança como acréscimo que dispensa o rótulo.

## Provas
- `tests.test_catraca.ModulosQueDecidemVeredito`: 5 testes, `OK`, na cópia de revisão.
- Comparação das listas e sondas em repositório temporário, com as funções da própria catraca.
- Suíte e mutação das quatro specs deste PR: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais e a classe de testes do item. Suíte e mutação só no CI. A contagem de PRs que passariam a pedir o rótulo, citada no PR, não foi refeita.
