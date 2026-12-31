---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-pesos-das-partes
commit: 318cffbf3108dab4348dda5f119a1cec67420c57
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, pesos da divisão da suíte (PR 2052, E900.1485)

Aprovado, sem mudança a pedir. Os pesos decidem só em que parte e em que processo cada teste roda, nunca se ele roda. Nenhum teste de trava, catraca ou hook saiu das partes exigidas para o merge.

- ci: 318cffbf3108dab4348dda5f119a1cec67420c57 verde
- afrouxamento real: não. Nenhuma regra, teste, prazo, teto ou job muda. O teste alterado ficou mais estrito: exige mensagem de até 4096 caracteres, contra 12400 na linha inteira antes. O único efeito para menos é de leitura: a anotação de falha mostra menos texto, e o job segue vermelho.

## Gatilhos
Gatilhos: nenhum da lista da R-SEGURANCA no diff; parecer pedido porque a divisão da suíte decide a prova exigida no merge

## Achados

## Sondas
- S1 · peso de chave que não existe (`test_a.Nada`, `test_zzz`), numa suíte fictícia de 5 testes em 2 partes · espera: os 5 testes divididos uma vez cada · obtido: os 5, sem erro da guarda
- S2 · peso zero, peso enorme e arquivo de pesos vazio, na mesma suíte · espera: nenhum teste some · obtido: os 5 testes cobertos nos três casos; com tudo em zero sai uma parte só no lugar de 2
- S3 · anotação de falha com 30 causas longas e um erro da guarda · espera: até 3900 caracteres · obtido: 3900, com 18 causas; o resto e o erro da guarda ficam fora da anotação

## Detalhe dos achados
Sem achado. O que foi conferido:

**Nenhum controle deixa de rodar.** As anotações de tempo das 10 partes, no CI do head (rodada 53013801531, primeira tentativa), somam 696 unidades, nenhuma repetida. Toda chave do arquivo de pesos aparece entre elas; as três de `evals` aparecem pelo último nome, como o leitor já espera. As 78 chaves separadas de antes seguem, e há 23 novas; nenhuma chave foi removida. A tentativa 2 reaproveitou os jobs da suíte e por isso os checks dela não trazem anotação.

**Peso errado ou chave sem dono não some com teste.** A unidade nasce dos testes achados, não dos pesos: chave sem teste não entra no plano, e teste sem chave fica na unidade do módulo (`scripts/suite-paralela.py:182`). Módulo sem peso recebe a mediana: `test_mescla_le_protecoes` não tem peso e rodou. Depois da divisão, `completude_da_divisao` compara os testes por ID com a descoberta inteira, e `conferir_completude` compara o que rodou com o esperado da parte; diferença reprova. Se os pesos dão menos partes que o pedido (S2), `dividir_por_unidade` aponta erro e a parte reprova, por leitura do código. O que um peso errado causa é parte desequilibrada, e o prazo esgotado sai vermelho.

**O limite de 3900.** Na anotação de tempos, a mensagem maior vira mais blocos. A maior desta rodada tem 3706 caracteres, e só a parte 7/10 precisou de 2 blocos. O teto de 8 blocos agora equivale a cerca de 31 mil caracteres por parte; acima dele a parte não anota tempo, e isso só afeta a próxima medida de pesos, não o veredito. Na anotação de falha, muitas causas longas podem tirar da vista o erro da guarda, que vem no fim (S3). O código de saída não depende da anotação, e o texto completo segue no log.

**Dado privado.** As linhas novas trazem só nomes de teste, segundos e números de rodadas e PRs deste repositório público. Sem e-mail, caminho de máquina nem credencial.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Testes rodados à mão: os dois módulos que cobrem a divisão e o teto dos pesos, 84 testes verdes. O mutante do limite foi provado pelo check de mutação do CI no mesmo head. Lacuna: a ferramenta de varredura de segredos não está nesta máquina; a busca foi por padrão de texto nas linhas novas.
