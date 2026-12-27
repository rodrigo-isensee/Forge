---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-manifesto-nao-arquivo
commit: 2447657ed405ebfcea6eb8eadea3210c5e9eb7ca
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, E900.453 (PR 1813)

Aprovado, com uma recomendação que não segura o merge. O pipe e o atalho quebrado no lugar do manifesto passam a sair com erro e código 2.

Gatilhos: CI/CD (leitura do resultado dos checks exigidos; `bin/forge-vigiar-ci`).

- ci: 2447657ed405ebfcea6eb8eadea3210c5e9eb7ca verde

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:186 · não explorável: a pasta do manifesto que é atalho quebrado, arquivo ou pipe conta como manifesto ausente e dá verde sem o piso, como na develop. Correção: no ausente, dar defeito se a pasta existe (ou é atalho) e não é pasta.

## Sondas

## Respostas às perguntas
1. **Algum manifesto ainda prende o vigia?** Nenhum dos 20 casos sondados prendeu. O tipo é conferido antes da leitura (`bin/forge-vigiar-ci:180`). Sobra a troca do arquivo por um pipe entre a conferência e a leitura, que não foi exercitada: exige escrita na cópia no instante exato e só prende o vigia, sem dar verde.
2. **Algum dá verde sem o piso?** O arquivo do manifesto com defeito, não. A pasta dele com defeito, sim, em três formas: é o A1, resto da recomendação do parecer do PR 1792. Manifesto ausente e manifesto de outro plugin seguem sem o piso, que é o comportamento definido.
3. **Por que o A1 não é explorável:** quem o provoca já escreve na cópia local e poderia trocar o manifesto inteiro por outro válido. O vigia só informa: os exigidos lidos do destino continuam valendo (`bin/forge-vigiar-ci:305`), e o merge depende dos checks do servidor.
4. **O caminho e a causa saem escapados?** O caminho, sim (`bin/forge-vigiar-ci:314`): com sequência de terminal, retorno de carro, separador de linha, inversão de direção e byte fora da codificação, a saída ficou em uma linha só. A causa não passa pelo `escapar`, e não precisa: é texto fixo ou a descrição do erro dada pelo sistema (`:185`), sem dado da cópia.

## Há afrouxamento real de controle?
**afrouxamento real: não.** O piso, os exigidos e o veredito não mudaram. Os dois casos de teste alterados (`pasta` e `link em laço`) seguem por igualdade exata, com o mesmo código 2 e a mensagem nova.

## Provas
- Matriz em repositórios de brinquedo, com a leitura do PR simulada: 20 formas do manifesto ou da pasta dele e 5 nomes de pasta hostis. Manifesto do Forge: o piso segurou a primeira leitura. Pipe, pasta, dispositivos, atalho quebrado (simples e em cadeia), em laço, com nome longo e para arquivos especiais do sistema, arquivo vazio e arquivo de 300 MB: `fim=erro` e código 2.
- `tests.test_vigiar_ci_manifesto`: 8 testes, `OK`, na cópia de revisão.
- Suíte e mutação da spec do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Não exercitados: soquete no lugar do manifesto, que o ambiente não deixa criar, e a leitura negada por permissão de arquivo, porque o ambiente roda como administrador (o teste do PR a forja). Suíte e mutação só no CI.
