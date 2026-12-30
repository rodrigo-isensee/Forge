---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-rede-neutra-resto
commit: ce3398c8fd01c10e6fdbdbb5b4734d47b3b5eafc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, etapa E900.1034 (PR 1994, revalidação)

Gatilhos: controle do Forge (atualização do projeto e abertura pelo atalho, que rodam fora do sandbox)

- ci: ce3398c8fd01c10e6fdbdbb5b4734d47b3b5eafc verde

Resumo: os dois pontos da rodada anterior estão fechados. O caminho novo de rede usa a rede do usuário, não roda programa indicado pela cópia e só acrescenta objetos ao repositório. O resto declarado pelo autor é de severidade baixa e não segura o PR.

afrouxamento real: não. O delta só acrescenta uma recusa e uma parada antes de mesclar ou trocar de branch. Nenhuma conferência saiu, e as specs de mutação alteradas acompanham as linhas que mudaram.

## Sondas

## Detalhe dos achados
Lido: o delta `046a2774d..ce3398c8f` nas duas ferramentas, o teste e as specs de mutação da etapa.

**A1 fechado.** `fetch.bundleURI` da cópia entrou no padrão que recusa a busca (`bin/forge_sempre_atual.py:60`). Na mesma sonda, o segundo endereço não é mais contatado e a develop fica como estava, com o que fazer no aviso. Teste: `test_segundo_endereco_da_copia`.

**Cópia parcial (o "aberto 1" anterior) fechada no caso comum.** O avanço da develop, a mesclagem na branch do upgrade e a troca para a develop recebem antes os arquivos que faltam (`trazer_arquivos`, em `bin/forge-atualizar`). Na mesma sonda, o programa indicado pela cópia rodava no avanço e agora não roda.

**O caminho novo de rede.** Sondado em cópia parcial e em cópia inteira:

| O que se conferiu | Resultado |
|---|---|
| Programas de rede, ganchos, vigia, filtros e programas de diff ou de mesclagem da cópia | não rodam |
| Troca de endereço e `uploadpack` da cópia | não busca; para e diz o que fazer |
| O que grava | só objetos; referências, config, índice e arquivos de trabalho iguais antes e depois |
| Arquivos que faltavam na diferença, binários inclusos | todos trazidos |
| Cópia inteira | nenhum contato com a rede |

**Segundo remoto de objetos na cópia parcial.** Severidade informativa; não segura o PR. Se a config da cópia declara outro remoto como fonte de objetos, o que falta pode vir do endereço dele, com o ssh do usuário. O git confere cada objeto pelo hash, e a develop não muda. É a mesma confiança dada ao endereço do `origin`, que está no mesmo arquivo, e o git comum já fazia isso antes do PR.

**Resto declarado: mesclagem com mais de uma base comum.** Severidade baixa; não segura o PR. Confirmado: nesse caso o git ainda pode buscar, com a config da cópia, um arquivo das bases dessas bases. Pede três condições juntas: cópia parcial, histórico cruzado e config da cópia alterada. Não dá poder novo, porque a mesma mesclagem já roda os ganchos do projeto, e quem altera a config também os alcança. Já era assim na base. Nas sondas, quando a busca falhou, a mesclagem foi desfeita e a branch ficou como estava. Vai por cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do delta, o módulo de teste da etapa (24 testes, verde), as sondas da rodada anterior e as do caminho novo, em repositório, casa e remoto descartáveis, sem saída para a rede. A atualização de verdade não foi rodada. Suíte e mutação são as do CI.
