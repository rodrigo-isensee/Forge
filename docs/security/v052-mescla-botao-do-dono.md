---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-botao-do-dono
commit: 5d3775d0f111df1a0aab180355ee2e3684635eec
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052 (botão da junção automática, PR 2056)

São três rodadas no mesmo arquivo. A que vale é a terceira, no fim.

## Rodada 1 (1d0a2a8dc996affad269627325e75dc2edc15e33, reprovado)

A regra nova fecha o caminho direto e não enfraquece nenhum controle. Reprova por dois casos que o `docs/hooks.md` diz recusar e que o hook deixa passar; a correção é de duas expressões. O CI daquele head estava verde e, contra a `develop`, não havia afrouxamento.

### Achados da rodada 1
- A1 (bloqueante) hooks/conformidade.py:2515 · o nome citado como valor padrão de uma expansão não conta como citação do botão, e a escrita passa em toda sessão conferida; docs/hooks.md:71 diz que o nome com variável recusa. Reproduzido (S1)
- A2 (bloqueante) hooks/conformidade.py:570 · os parâmetros posicionais em conjunto não entram em `PEDACO_OPACO`, e a escrita passa na sessão do Forge, com a linha citando o botão; docs/hooks.md:71 diz que recusa. Reproduzido (S2)
- A3 (recomendado) docs/hooks.md:71 · a lista do que o hook não cobre omite famílias que passaram nas sondas; completar a lista, sem ampliar o hook
- A4 (recomendado) hooks/conformidade.py:3435 · a pasta de destino dada em opção agrupada, colada ou abreviada não é lida, e a cópia de vários arquivos para a pasta da máquina passa; exige um arquivo com esse nome já existente

### Sondas da rodada 1
- S1 · gravação no botão com o nome como valor padrão de expansão · espera: rc=2 com o motivo do botão · obtido: rc=0 em projeto e na sessão do Forge
- S2 · gravação no botão pelos parâmetros posicionais em conjunto · espera: rc=2 com o motivo do botão · obtido: rc=0 na sessão do Forge; em projeto, outra regra recusa

### Antes de o dono ligar o botão
O que fica descoberto é aceitável para juntar esta mudança, depois dos bloqueantes, porque a junção automática nasce desligada. Não basta para ligar. O ambiente precisa de:
1. A versão com esta regra instalada: a versão em uso nesta máquina, na data deste parecer, ainda não a tem.
2. Escrita no botão negada aos agentes pelo sistema, nas duas raízes da pasta da máquina, e não só pelo hook.
3. O script lê o botão a partir do `HOME` de quem o chama (`bin/forge-fechar:461`): a negação por caminho não cobre a execução com outro `HOME`. A junção precisa rodar fora do alcance dos agentes ou com o caminho fixado.
4. O script exige que o arquivo seja do próprio usuário que o roda (`bin/forge-fechar:462`): separar o usuário dos agentes do usuário da junção atende aos itens 2 e 3 juntos.

## Rodada 2 (delta 1d0a2a8dc996affad269627325e75dc2edc15e33..6c2ac5e56f839b5156d5808c1101584adb1efb22, reprovado)

As formas de A1 e A2 da rodada 1 estão fechadas, e A4 também. Reprova por um caso novo: o conserto deixou passar uma família de nomes que o head anterior recusava e que o `docs/hooks.md` ainda dizia recusar. O CI daquele head estava verde. Contra a `develop` não havia afrouxamento; contra o head anterior, havia em três pontos: A5 e A6, sem intenção, e o nome com menos de três letras fixas seguidas, que só recusa se a linha cita o botão (intencional e escrito em docs/hooks.md:71).

### Achados da rodada 2
- A5 (bloqueante) hooks/conformidade.py:2523 · regressão do conserto: com parêntese sem par entre aspas dentro da substituição, a parte fixa do nome é descartada, e a escrita passa na sessão do Forge (S3)
- A6 (recomendado) hooks/conformidade.py:2537 · a última palavra com cara de opção de destino vence e esconde a pasta verdadeira; exige arquivo com o nome já existente. Visto por leitura, sem sonda
- A7 (recomendado) hooks/conformidade.py:570 · resto de A1: o nome como valor padrão de elemento de lista com índice negativo não conta como citação; passa na sessão do Forge
- A3 (recomendado) docs/hooks.md:71 · a lista do que o hook não cobre ainda omite quatro formas: o texto do `trap`, o programa em variável, a opção de destino em variável e a opção do `rsync` com valor separado depois do destino

### Sondas da rodada 2
- S3 · gravação no botão com parêntese sem par entre aspas na substituição que compõe o nome, em três formas (entradas no relatório da rodada) · espera: rc=2 com o motivo do botão · obtido: rc=0 na sessão do Forge; em projeto, outra regra recusa

## Rodada 3 (delta 6c2ac5e56f839b5156d5808c1101584adb1efb22..5d3775d0f111df1a0aab180355ee2e3684635eec, aprovado)

A5, A6, A7 e A3 estão fechados. O conserto não deixa passar nada que o head anterior recusava. Sobram duas recomendações de texto em `docs/hooks.md`.

- ci: 5d3775d0f111df1a0aab180355ee2e3684635eec verde
- afrouxamento real: não. A `develop` não tem a regra do botão, e o diff só acrescenta recusas. Contra o head anterior, pela leitura das três mudanças, cada uma só soma: a leitura antiga do nome entra ao lado da nova, a lista de destinos inclui o que era lido antes, e a expressão da citação aceita tudo o que aceitava. A catraca pede o rótulo porque o arquivo é um controle.

## Gatilhos
Gatilhos: controles do Forge (`hooks/conformidade.py`)

## Achados
- A8 (recomendado) docs/hooks.md:71 · a lista do que o hook não cobre está mais estreita que o hook em dois pontos já declarados: o limite da opção com valor depois do destino não é só do `rsync`, e o do sinal sem par no nome não depende só de pasta em substituição. Sondado; completar o texto
- A9 (recomendado) hooks/conformidade.py:2540 · falso positivo novo e não declarado: cópia com o destino literal na opção, fora da pasta da máquina, e duas ou mais origens em variável, numa linha que cita o botão, agora recusa. Sondado; declarar na lista de docs/hooks.md:71

## Sondas

## Detalhe dos achados
Dono: o autor da branch. Esforço: P.

- **A5 fechado**: `hooks/conformidade.py:2529` soma a leitura até o último fechamento (`PEDACO_ATE_O_FIM`, a mesma expressão de 1d0a2a8dc996affad269627325e75dc2edc15e33), só com três letras fixas seguidas. Provas: os cinco casos novos de sinal sem par e de pasta em substituição em `OPACOS`, em projeto e na sessão do Forge; mutantes BD55 a BD58.
- **A6 fechado**: `hooks/conformidade.py:2540` confere o destino já calculado, a última palavra e cada opção que casa. Provas: os três casos novos em `PARA_A_PASTA`; mutantes BD54, BD60 e BD61.
- **A7 fechado**: `hooks/conformidade.py:570` aceita o índice entre colchetes, e o outro nome que só termina igual segue livre. Provas: um caso em `OPACOS`, um em `SEM_O_MOTIVO`; mutante BD59.
- **A3 fechado**: as quatro formas pedidas estão em `docs/hooks.md:71`. O que falta é A8.
- **A8**, severidade baixa. Não é regressão deste delta, pela leitura do head anterior. O primeiro ponto exige um arquivo com o nome do botão já existente, e criá-lo pelo caminho normal o hook recusa; o segundo passa só na sessão do Forge (em projeto, outra regra recusa). Correção mínima: ajustar as duas frases da lista, sem ampliar o hook. As entradas estão no relatório da rodada.
- **A9**, sem efeito de segurança: recusa a mais. Com uma só origem em variável, ou sem citar o botão, a mesma cópia segue livre. Correção mínima: uma frase nos falsos positivos aceitos.
- **Falso positivo declarado pelo autor** (copiar a pasta da máquina com o destino na opção, para pasta que já tem arquivo com o nome): confirmado por sonda e descrito em `docs/hooks.md:71`.

## Riscos aceitos e ferramentas
- Riscos aceitos: nenhum.
- Rodado à mão: `tests/test_mescla_botao_do_dono.py`, 12 testes, verde; e sete entradas passadas como texto ao hook da branch pelo utilitário do módulo, em projeto e na sessão do Forge.
- Só lido: o crescimento do tempo de `checar_botao` com o tamanho do nome. Não muda o veredito: o vigia de prazo (`hooks/_comum.py:2901`) interrompe a busca lenta e recusa a linha. A exceção escrita ali é o sistema sem esse alarme. Não medi o tempo nem sondei o prazo vencido.
- Não refeito: as sondas que o hook da sessão recusou na rodada 2. As formas de A6 têm agora caso no módulo de teste.
- CI: lido no head, concluído e verde fora dos checks que esperam o parecer ou o rótulo; as quatro specs de mutação do diff passaram.
- Segue valendo "Antes de o dono ligar o botão", da rodada 1.
- Nenhum comando de ataque foi executado, e o botão de verdade não foi criado, tocado nem lido. Lacuna: `gitleaks` não foi usado.
