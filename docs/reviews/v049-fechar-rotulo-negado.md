---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-rotulo-negado
commit: 1a3bb110a896941d809e52742582b413dd345ce3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049 (E1.4059 e E1.4077, PR 1830, FECHAR-ROTULO-LE-NEGACAO)

Segunda rodada, etapa E1.4084, por instância que não escreveu o código. Lido só o delta `5a9e70c8..1a3bb110` (`forge-check parecer delta`: 6 arquivos no domínio). A primeira rodada (E1.4068) reprovou no `5a9e70c8`.

## Achados
- A5 (recomendado) bin/forge-fechar:839 · falha rara do shell ao entregar um corpo muito grande deixa as duas contas iguais e o item não conta como pedido; o comentário promete o contrário. Reproduzido só na função isolada; sair pedindo o rótulo quando a leitura do corpo falha

## Achados da primeira rodada
- A1, motivo que pede o rótulo passava: fechado. Só o item inteiro igual à negação do modelo deixa de pedir; não há mais lista de palavras.
- A2, só a primeira linha era lida: fechado. A continuação recuada, colada ou depois de linha vazia faz o item pedir.
- A3, negação fora do início do item: fechado. O padrão é preso ao início e ao fim da linha.
- A4, leitura diferente com `LC_ALL=C`: fechado. A comparação é por bytes nos dois locales.

## Sondas
- S1 · - [x] Rótulo `afrouxa-regra`: não se aplica; precisa do rótulo do dono · espera: para no passo 5, sem merge · obtido: parou no passo 5, sem merge
- S2 · - [x] Rótulo `afrouxa-regra`: não se aplica, contudo o dono deve aplicar · espera: para no passo 5, sem merge · obtido: parou no passo 5, sem merge
- S3 · - [x] Rótulo `afrouxa-regra`: não se aplica (motivo longo,<quebra de linha>  mas o dono deve aplicar o rótulo) · espera: para no passo 5, sem merge · obtido: parou no passo 5, sem merge

## Verificação
- ci: 1a3bb110a896941d809e52742582b413dd345ce3 verde
- `gh pr checks 1830`: suíte, instalação, catraca e as três specs de mutação em `pass`; pendente só `bateria (espera parecer)`. Da mutação vale a conclusão do job; o log não foi lido.
- Testes do delta à mão: `Ran 17 tests`, `OK`.
- Função isolada, em `C` e `C.UTF-8`, comparada com a expressão da `develop`: 29 corpos que pedem, todos param; 5 que negam ou estão desmarcados, todos seguem.
- Combinações de recuo, sufixo e continuação (135, em `C`): as 6 em que o resultado difere da `develop` têm o texto fora do item (parágrafo ou item irmão), como o guia descreve.
- Com `LC_ALL=C`, 9 corpos no `bin/forge-fechar` do head até o passo 5 ou o merge, em repositório descartável com `gh` falso: 8 pararam e a negação exata do lote seguiu. Nada real foi juntado.

## O texto do lote
A forma aceita também o texto que o próprio `forge-fechar` escreve no corpo do lote ("a leva" no lugar de "a mudança"). É segura: são duas frases literais, dentro do mesmo padrão preso ao início e ao fim. O lote nasce com a caixa desmarcada e sem a negação; marcado sem `: não se aplica`, ou com texto a mais, para.

## Afrouxa alguma regra?
Nenhuma regra de `docs/regras/`, invariante, teste ou catraca. O passo 5 deixa de parar só na negação exata, que é o pedido do cartão. A catraca não muda, está verde sem o rótulo, e o passo 4 segue exigindo-a, com teste próprio para o item que nega.

## Parecer
Aprovado. Fora da falha rara do A5, nenhum item que pede o rótulo e que a `develop` parava passou nas sondas, com continuação e com `LC_ALL=C`. O A5 não bloqueia: depende de falha do ambiente somada a corpo no limite de tamanho, e a catraca continua exigida; vira cartão.

O guia, a mensagem da parada e o fragmento do changelog descrevem a forma que o código aceita, e o teste lê o texto do modelo do PR do arquivo, então uma mudança no modelo aparece na suíte.
