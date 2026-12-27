---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-prova-arquivo-forma
commit: 3e1f58a8f629b15574c8832ac041db09e250d644
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049, prova de arquivo fora da forma (E1.4065, PR 1829)

Diff inteiro lido contra a `develop` (merge-base 91917c8cd01416cb86b49a5623bd14e5f0d0a895): `bin/forge-check`, o fragmento do changelog, a spec de mutação e o teste novo. Revisor sem autoria no código.

## Achados
- A1 (recomendado) docs/regras/R-PROVA.md:13 · a regra lista o tipo `arquivo`, mas não diz a forma agora exigida (`test -e|-f|-d|-s <caminho>`, um caminho por PQ); quem escreve o brief à mão só a descobre na recusa. Acrescentar a forma ao lado da do PQ `cmd`.

## Parecer
Aprovado.

1. **Mesma regra nos dois lugares.** O selo (`conferir_pq`) e a entrega (`prova_do_arquivo`) leem a forma só de `caminho_da_prova` e extraem o comando com a mesma expressão. Sonda sobre os 16168 briefs gravados, com 7036 provas `arquivo`: nenhuma divergência entre o selo e a entrega.
2. **Mensagem.** As duas dão a forma certa e "um caminho por PQ"; a da entrega acrescenta corrigir a linha e selar de novo.
3. **Gerador.** O único texto de prova `arquivo` que o `brief gerar` escreve é `test -e <caminho>`, inclusive para o papel sem Bash, e ele é aceito. O teste do PR prende isso para a etapa de código.
4. **Brief antigo já selado.** Tem saída: a entrega reprova, corrige-se a linha, sela-se de novo e a entrega cumpre; o teste percorre o caminho inteiro. Na mesma sonda, 236 provas antigas estão fora da forma (caminho sem `test`, na maioria das lidas); elas só reprovam se a entrega for conferida de novo.
5. **Afrouxa regra? Não.** O PR só aperta: o que saía como "não conferido", sem reprovar, passa a reprovar, e o caminho vazio, que era lido como a raiz do commit, também. Nenhuma forma recusada antes passa a ser aceita. As duas linhas `isentas` da spec cobrem a condição que mudou de função, provada pelos mutantes novos. A catraca pede o rótulo do dono porque o arquivo é de controle, não por afrouxamento.
6. **Tamanho e testes.** 33 linhas mudadas em `bin/forge-check`, um comportamento só. `python3 -m unittest tests.test_prova_arquivo_forma`: 8 testes, OK. Mutação do diff no CI: os 8 mutantes de `tests/mutantes/v049-prova-arquivo-forma.json` morreram.

Limite que já existia e o PR declara: `-f`, `-d` e `-s` conferem só a existência do caminho, não o tipo nem o tamanho.

CI do PR lido com `gh pr checks 1829`: verde fora os checks que esperam o parecer ou o rótulo.

- ci: 3e1f58a8f629b15574c8832ac041db09e250d644 verde
