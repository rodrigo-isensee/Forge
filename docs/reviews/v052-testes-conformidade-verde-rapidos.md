---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-conformidade-verde-rapidos
commit: 07b1af9773d3b56a5a0288939f6a1c8252947d36
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052 (E900.1797), test_conformidade_verde com o hook compilado (PR 2099)

Lido: o diff inteiro contra a base (`c5ed6a38467ef296cdba5437039659c6db1e80c9`), 1 commit e 2 arquivos; o `runpy` do Python instalado; nos hooks, o uso de `__file__`, `__main__`, `sys.argv` e `sys.path`; no `bin/forge-mutante`, `gravar` e quem a chama.

## Sondas
- S1 · módulo de sonda no lugar do hook, nos dois lançadores · espera: mesmo contexto · obtido: iguais `__name__`, `__file__`, `sys.argv`, `sys.path[0]`, `__package__`, `sys.modules['__main__']` e o modo isolado
- S2 · 10 testes do módulo, cada chamada do hook repetida com o lançador antigo · espera: mesmo código de saída, stdout e stderr · obtido: 111 pares, 0 divergentes (88 recusas, 23 passagens)
- S3 · fonte trocado, mesmo tamanho e data nova, com compilado em disco · espera: os dois lançadores veem a troca · obtido: os dois veem
- S4 · fonte trocado, mesmo tamanho e mesmo segundo, com compilado em disco · espera: só o antigo vê a troca · obtido: isso
- S5 · junção simulada com a `develop` em c354a155ea09ec18eeeac0bdd1fd8d2c50d20e7e · espera: sem conflito · obtido: sem conflito

## Parecer
**Aprovado**, sem achado.

afrouxamento real: não. Nenhum teste, asserção, comando ou papel muda. O filho segue em processo próprio, com `-I`, e roda o mesmo arquivo do hook.

- ci: 07b1af9773d3b56a5a0288939f6a1c8252947d36 verde

### O que pode mudar o resultado
- **Compilado velho:** só vale se o fonte mudar com o mesmo tamanho no mesmo segundo (S4). O `gravar` do `bin/forge-mutante` dá a cada escrita um segundo próprio, na troca e na volta ao original, e o CI parte de uma cópia limpa. Os módulos irmãos do hook já eram lidos pelo compilado antes deste PR.
- **Nome do módulo:** a pasta do hook é a primeira do `sys.path`, e o `-I` tira a pasta corrente e o ambiente. Outro `conformidade` não entra na frente.
- **`__file__`, `argv`, `sys.path` e `__main__`:** iguais (S1). `__spec__`, `__loader__` e `__cached__` mudam, e os hooks não os leem.
- **Caminho do script na chamada:** deixa de escolher o que roda; quem escolhe é a pasta. As três chamadas passam a mesma pasta, então nada muda hoje.
- **Execução direta, como em produção:** segue coberta por `ComProjeto`.

### Testes e CI
- CI do head: todos os checks concluídos e verdes, com as 10 partes da suíte, a instalação e a catraca; os 5 pulados são os do push na `develop` e a cobertura informativa.
- Revisão em duas etapas, no mesmo head: S2 rodou na primeira e não foi repetida; S1, S3, S4 e S5 foram refeitas na segunda.
- Não rodei a suíte nem a mutação. A prova de mutação com o lançador novo roda à parte, no CI, e é do QA.
