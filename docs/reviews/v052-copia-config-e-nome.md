---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-config-e-nome
commit: 755ce9a505b0bb4a9613860ac07a82ca5791e839
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, PR 1984 (E900.936)

## Achados
- A1 (recomendado) bin/forge-copia:224 · a tabela não escapa as marcas de direção U+061C, U+200E e U+200F, que o repr escapa: na linha do varrer o nome sai escapado e o caminho no motivo, cru. Não forja linha nem inverte o texto como U+202E; incluir as três iguala as duas formas.

## Parecer
Aprovado. O diff faz o que a etapa E900.919 pede, em dois commits coerentes, e só aperta.

afrouxamento real: não. O que antes tirava a confiança da config do principal (include, includeIf, worktreeConfig verdadeiro, config que não se lê) segue tirando; entram os outros valores que o git lê como verdadeiro e o valor que ele não entende. O escape só muda o texto impresso, nunca o veredito nem o código de saída. Não pede rótulo.

- **Valor booleano:** quem o lê é o próprio git, com `--type=bool --get-all`; não há lista à mão. rc 1 é a chave ausente; outro rc não é confiável. Com a chave repetida, um só verdadeiro basta, mais estrito que o último valor do git.
- **Caminho no motivo:** as recusas, as três saídas do `apagar` e a linha do `varrer` passam pela mesma tabela. O `--seco` do `limpar` e as linhas do `.lixo` já usavam o repr, com o mesmo escape. Sondei a tabela: nenhum caractere que o `splitlines` do Python parte fica fora dela.
- **Lista de dependentes da base:** é a única recusa de várias linhas de propósito; vai no parâmetro `lista` e mantém as quebras. Os caminhos dela chegam escapados por quem chama, como diz a docstring.
- **Leitores da saída:** nenhum mudou de formato. `bin/forge-fechar` usa o código de saída do `limpar`; `scripts/jarvis-forge` e `scripts/jarvis` repetem a última linha do registro. O caminho comum sai igual, com teste próprio.
- **Fora do item:** a linha de criação do `clone` e da `worktree` ainda mostra o caminho cru; o PR o declara e ela não é motivo de ficar nem de sair.
- **Testes:** `tests/test_forge_copia_varrer.py` rodado aqui: 140 testes, OK. A mutação da spec do diff está verde no CI; a suíte é a do CI.

- ci: 755ce9a505b0bb4a9613860ac07a82ca5791e839 verde
