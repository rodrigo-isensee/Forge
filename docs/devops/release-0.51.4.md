---
tipo: revisao-devops
contrato: 1
pedido: release-0.51.4
branch: melhoria/release-0.51.4
commit: 6d9ac2a5366d5d064fb185c2d71bf3b074ff8a94
parecer: aprovado
revisor: forge:devops-engineer
data: 2027-01-01
---
# Review de devops: release-0.51.4, a leva contra a main (PR 2083)

- ci: 6d9ac2a5366d5d064fb185c2d71bf3b074ff8a94 verde

afrouxamento real: sim. A versão leva à homolog e à main conferências que passam a aceitar o que antes recusavam, no CI da fábrica (PR 2015), no modelo de CI dos projetos (PR 2021) e nas ferramentas e travas; a marca em si não afrouxa nada. A tabela abaixo é a do corpo do PR 2083, com a decisão que cobre cada linha.

## Achados
- A1 (recomendado) CHANGELOG.md:9 · volta: quem arquivou provas e volta para a 0.51.3 precisa rodar antes o `--voltar`, que só a 0.51.4 tem. O corpo do PR e o roteiro mandam esperar as sessões para arquivar, mas não dizem esse passo da volta.
- A2 (recomendado) .github/workflows/diario.yml:14 · `actionlint` e `zizmor` ausentes na estação: os workflows do conjunto não passaram por eles nesta revisão; quem instala é `scripts/preparar-estacao.sh`.
- A3 (recomendado) docs/kanban/fechamento-0514.md:19 · o roteiro manda reverter o PR 2021 "antes da marca", e a marca já existe; com o não do dono, o caminho é o do item 5 da seção 7 (anexar à versão, refazer CI e pareceres). Acertar a frase.

## Regras afrouxadas na versão

| PR | O que passou a ser aceito | Decisão que cobre |
|---|---|---|
| #2009 | O endereço do repositório com e sem `.git` no fim conta como o mesmo no registro de autoria do parecer | decisão do dono de 30/12 07:55 |
| #2011 | A catraca lê o texto do PR como a página o mostra: aceita o que vem depois de um sinal de comentário que é texto, ou de uma quebra de linha de outro tipo | decisão do dono de 30/12 14:54 |
| #2013 | O leitor aceita a prova que está na parte arquivada. Durou até o #2025, que pôs a parte sob a mesma guarda | decisões do dono de 29/12 18:00 e 30/12 14:53 |
| #2024 | O mesmo do #2013, nos outros leitores. Encerrado também pelo #2025 | decisões do dono de 29/12 18:00 e 30/12 14:54 |
| #2015 | O envio só de parecer não repete a suíte que o mesmo conteúdo já passou no PR; vale a rodada com todas as partes verdes, mesmo ainda aberta | pedido do dono de 30/12 11:51 e decisão de 30/12 14:54 |
| #2021 | No modelo de CI dos projetos, a junção não repete a suíte já verde no PR com o mesmo conteúdo. A falha que depende de algo fora do conteúdo deixa de aparecer nesse push. O PR não levou o rótulo | pedido do dono de 30/12 11:51; a confirmação para o modelo dos projetos foi pedida ao dono e está em aberto |
| #2027 | Três recusas da ferramenta de mutação que não eram falha de teste deixam de reprovar | decisão do dono de 30/12 15:24, item 1 |
| #2028 | No Forge, o autor entrega sem esperar o CI terminar; a conferência da entrega e a junção seguem exigindo o verde | decisão do dono de 30/12 15:24, item 2 |
| #2034 | A junção automática na develop existe e nasce desligada; só o dono a liga. Só o QA a conta como afrouxamento, e só com ela ligada. O PR não levou o rótulo | decisão do dono de 30/12 15:24, item 4 |
| #2038 | O teste só renomeado, com o corpo igual, não conta como apagado | decisão do dono de 30/12 15:24, item 7c |
| #2040 | O teste do orçamento de 1 MB conta só o tempo de processador. Só o QA o conta como afrouxamento, estreito. O PR não levou o rótulo | decisão do dono de 30/12 15:24, item 13 |
| #2045 | A conferência prévia do nome do teste aceita alguns nomes que recusava | decisão do dono de 31/12 12:04 |
| #2049 | A limpeza tira a cópia cujo commit local está inteiro num commit do servidor; perdem-se a mensagem, o autor, a data e os nomes locais | decisão do dono de 30/12 15:24, item 5 |
| #2058 | O autor roda na máquina só o teste do próprio item; os outros ficam com o CI do PR, obrigatório antes de juntar | decisão do dono de 31/12 10:44 |
| #2078 | A prova antiga pode sair do pedido, só pela ferramenta, para uma parte com a mesma guarda; nada se apaga | decisão do dono de 29/12 18:00 |

Duas perguntas ao dono seguem em aberto e este parecer não as dá por decididas: a exceção à `R-QA` (PR 2058) nos títulos da promoção e do PR da main, e o PR 2021.

## Detalhes
Aprovado. Não achei, no conjunto, defeito que quebre quem atualiza, perca dado ou abra furo explorável. Cada PR tem o parecer próprio; aqui li o diff de `.github/`, do modelo de CI, de `scripts/ci-reaproveita.py`, dos comandos de atualizar e voltar, do roteiro do fechamento e do corpo do PR. O código de `bin/` e `hooks/` não foi relido linha a linha.

### O que o conjunto muda
- CI da fábrica (`ci.yml`): o envio só de parecer compara o merge de teste com o de um head anterior, espera até 20 minutos a rodada aberta e desiste em vermelho, cancelamento, conflito ou resposta cortada (PRs 2015 e 2047; o 2079 é comentário). Permissões iguais; nenhum gatilho novo. Junto do PR 2028 e do 2058, o CI do PR fica como a prova dos testes, e os checks exigidos da develop, da homolog e da main são os mesmos três (`bateria`, `bateria (python 3.14)`, `catraca`), lidos dos rulesets.
- Diário (`diario.yml`): ganha o gatilho de PR fechado na develop, só com a suíte 3.14 e o aviso na issue; PR não mesclado não roda nada. Fica fora da espera do push, que o fechamento lê.
- Modelo de CI de projeto: o push da junção pula a suíte com prova da mesma árvore. Vale para projeto novo; `forge atualizar` e o plugin não reescrevem o `ci.yml` de projeto que já existe, segundo o corpo do PR. O cache da stack segue como ponto recomendado do parecer do PR 2021.
- Publicação: `release.yml`, `scripts/arvore-testada.py` sem diferença contra a main.
- Instalação: `bin/forge-atualizar`, `bin/forge-voltar-versao`, `scripts/jarvis-forge`, `scripts/preparar-estacao.sh`, `scripts/instalar-atalho.sh` e `hooks/hooks.json` sem diferença contra a main; o manifesto muda só a versão. Os hooks, o `forge-copia` e os módulos novos de `bin/` vão com o plugin; `instalação (python 3.14)` verde no head.

### A versão publica sozinha neste head?
Sim, depois dos três degraus (marca na develop, promoção na homolog, PR na main): o push na main dispara o `release.yml`, que cria a tag e a release sem passo manual.
- A tag `v0.51.4` não existe. Versão 0.51.4 nos dois manifestos, `changelog.d/` só com o README.
- As notas da seção têm 34128 caracteres, abaixo do limite de 125000 de uma release. A primeira linha não é `Guarda: não`, e o diff toca caminho de guarda: não nasce a marca `sem-guarda/`, como deve.
- `origin/main` e `origin/homolog` têm o mesmo conteúdo, e o head junta nas duas sem conflito. Com a rodada do push da develop verde na marca, o `release.yml` reaproveita a prova; sem ela, roda a suíte em 10 partes com prazo de 15 minutos por parte (neste head a mais lenta levou 7min28s no `ci.yml`).

### Passos da promoção e volta para a 0.51.3
- Ensaio só de leitura no head: `promover-homolog.py --conferir-ref 6d9ac2a5366d5d064fb185c2d71bf3b074ff8a94` respondeu `não promovível` só pelo que ainda falta (os quatro pareceres da release e a linha `entrega conferida`, item 11 do roteiro). Pareceres da leva, versão, `CHANGELOG` e retro dos erros passaram. O aviso de tamanho saiu junto; o corpo do PR 2083 traz a linha `teto: excedido`.
- Conferidas por leitura ou ajuda: as opções do `promover-homolog.py`, do `forge-copia clone`, do `forge-changelog release --anexar`, do `forge-fechar` (`--ref`, `--dry-run`, `--promover`), do `forge-contador` (respondeu `20 de 20`) e do `jarvis-forge --atualizar-vigente`. A junção por merge commit é a que os rulesets da homolog e da main aceitam.
- Não rodados: nenhum push, PR, rótulo, junção ou publicação.
- Volta nos projetos: `forge voltar-versao` existe e volta o plugin para a tag anterior, desde que a atualização tenha sido por `forge atualizar`, que guarda o ponto de retorno; o roteiro diz isso. Para o Jarvis da fábrica o roteiro diz que não há volta pronta, o que confere com o `jarvis-forge`, que segue a develop. Falta só o passo do A1.
- A promoção depende da resposta do dono sobre a `R-QA`: a catraca da main recusa sem ela, segundo o roteiro e o corpo do PR. Não repeti as duas catracas contra a main.

### Ferramentas
`gh pr checks`, `gh run list`, leitura dos rulesets, `git diff` e `git merge-tree`. `shellcheck` presente (o do CI está verde em `bateria (verificações longas)`); `actionlint` e `zizmor` ausentes (A2). Suíte e mutação: valem as do CI do head. No Diário, as rodadas de PR de 14:46 e 15:17 (UTC) de 01/01 ficaram vermelhas e as quatro seguintes, verdes; não li o log das duas.

## Custo e rollback
`R-CUSTO`: sem serviço, runner ou ação pagos. O repositório é público e os runners são os padrão. Somam-se a suíte 3.14 em 5 partes por PR mesclado na develop e, no reaproveitamento, um job parado até 20 minutos no lugar das 10 partes; o artefato novo de cada rodada segue com 7 dias.

Volta da versão: nos projetos, `forge voltar-versao`, depois do `--voltar` de quem arquivou provas (A1). A release e a tag publicadas não se reescrevem (`tags-v-imutaveis`): o conserto para quem instala pela main é uma versão nova pelo mesmo fluxo. No CI da fábrica, reverter o PR 2015 ou o 2047; no projeto que copiou o modelo, reverter o commit do `ci.yml` dele.
