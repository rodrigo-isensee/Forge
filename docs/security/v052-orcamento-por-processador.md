---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-orcamento-por-processador
commit: 3db4dcce0822124b3086b75567579cbf120c294b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052-orcamento-por-processador (E900.1375)

O PR 2040 muda só o teste do orçamento de 1 MB, um mutante e o fragmento do changelog. O hook não muda.

- ci: 3db4dcce0822124b3086b75567579cbf120c294b verde

## Gatilhos
Gatilhos: controles do Forge (teste de guarda de um hook)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

- **Prender o hook:** o diff não toca `hooks/`. O prazo do hook na escrita segue em 10 s (`hooks/hooks.json:61`), independente deste teste. O caminho medido lê o alvo sem esperar por FIFO (`hooks/conformidade.py:1924`).
- **Tempo fora da conta:** a medida é do processo inteiro (`tests/test_decisao_a_mao_recusada.py:400` e `:402`) e não soma processo filho. O caminho do Write (`hooks/conformidade.py:2054` a `:2087` e `:1872` a `:1899`) não abre nenhum; o leitor do registro é carregado no próprio processo.
- **Asserções antigas:** os quatro corpos de 1 MB, o limite de 0,5 s e a conferência de que a decisão é recusada são os mesmos (`tests/test_decisao_a_mao_recusada.py:399` a `:403`). Só o relógio mudou.
- **Leitura cara:** segue reprovada, por teste (`tests/test_decisao_a_mao_recusada.py:416`) e pelo mutante de `tests/mutantes/v052-orcamento-por-processador.json`, cujo passo de mutação está verde no CI do head.
- **O que o teste deixa de acusar:** a espera sem processador (disco, trava). É o efeito aceito pelo dono no item 13 da tabela de 30/12, e o prazo do hook não depende dele.

afrouxamento real: não no controle (hook, prazo e limite iguais); o teste deixa de acusar só a espera sem processador, como a decisão 13 aceitou.

## Riscos aceitos e ferramentas
Nenhum risco novo a aceitar. Leitura estática do diff e do caminho medido, e o teste afetado rodado na cópia.
