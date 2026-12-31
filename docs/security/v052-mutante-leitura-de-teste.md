---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-leitura-de-teste
commit: 7d54081c9fcb55aa36a284aef8883c9f75ae6e36
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, leitura do teste declarado e da guarda do YAML (PR 2045, E900.1445)

Resumo: aprovado, sem achados. A leitura do YAML só aperta. A conferência do nome do teste fica mais permissiva em casos em que só a execução decide, e a rodada do mutante segue recusando o teste que não existe.

- ci: 7d54081c9fcb55aa36a284aef8883c9f75ae6e36 verde
- afrouxamento real: sim · a conferência estática do nome passa a aceitar nomes que antes recusava (nome que recebe outro valor depois da classe, atribuição em tupla, definição em bloco que pode não rodar), e entre eles pode haver teste inexistente; a barreira que resta é a rodada do mutante, que o dá como inválido. A parte do YAML não afrouxa nada.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-mutante`, em `PROTEGIDOS` de `tests/catraca.py`)

## Achados

## Sondas

## Detalhe dos achados
Lido: o diff de `ae85059e5d84c669901dd5d1289de9eda6cbe410` ao head, em `bin/forge-mutante`, nos testes e nas specs de mutantes. As specs antigas só foram realinhadas às linhas novas: nenhum mutante saiu, ficou isento ou virou equivalente.

**Nome do teste** (`bin/forge-mutante:1368` a `1435`). Comparei a versão da base, a do head e o carregador de testes real em 40 mil módulos gerados, dos quais 4.938 importam:
- Nenhum teste que existe é recusado pelo head (610 casos); a base recusava 143 deles.
- Dos que não existem, 740 que a base aceitava passam a ser recusados, e 546 que ela recusava passam a ser aceitos. Estes são o afrouxamento acima. É o mesmo tratamento que a atribuição simples já tinha.
- O nome que não aparece em definição nenhuma do módulo segue recusado.

Sem caminho de ataque: o teste que não carrega ou não roda sai `inválido` em `veredito` (`bin/forge-mutante:430`), no controle e no mutante, e o CI roda as specs do diff.

**Guarda do YAML** (`bin/forge-mutante:1135` a `1168` e `1205` a `1211`). Em 30.449 trocas geradas, o head nunca cobre uma guarda que a base não cobria: o filtro novo só retira cobertura. A troca que muda a escrita sem mudar o efeito ainda pode cobrir, como na base; decidir isso por leitura não é o objetivo do PR, e o mutante precisa morrer na rodada para o CI passar.

**Limites declarados no PR.** O do texto que não é comando falha fechado: recusa a mais, nunca aceita a mais. O da aspa sem par mantém o comportamento da base, sem ganho novo para quem escreve a spec. Nenhum dos dois é explorável para obter um aprovado falso novo.

**Tempo.** Em arquivo no limite de tamanho, com 16 mutantes, a pior entrada levou 6,4 s. Só afeta a rodada de quem escreveu o arquivo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado na cópia própria: o módulo de teste novo (21 testes verdes) e as sondas. A suíte e a mutação são as do CI no head. A rodada de um mutante em repositório descartável foi recusada pela carga da máquina; no lugar dela, conferi a função `veredito` com os dois registros possíveis. Lacuna: varredores de segredo e de análise estática não foram usados; o diff foi lido e não traz segredo, dependência nem workflow.
