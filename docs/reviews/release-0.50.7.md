---
tipo: review
contrato: 1
pedido: release-0.50.7
branch: melhoria/release-0.50.7
commit: 651580df5ed639b229119a9131a09946a14e83d8
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: leva da 0.50.7 contra a main (release-0.50.7 E2.1)

Lido: `origin/main..651580df`, com a main em 74d493495956e2a4e97bb5d8ddc4662d295e0ca0. São 65 PRs novos para a main e dois commits da marca. Cada PR já tem parecer próprio; aqui se julga o conjunto. A leva até d4b56179 foi lida numa leitura antecipada; por inteiro, agora, só o que veio depois: a marca, o mutante novo e o corpo do PR 1775.

## Achados
- A1 (bloqueante) bin/forge-upgrade:196 · Projeto limpo com filtro do git na própria config tem a atualização recusada (reproduzido: main sai 0, leva sai 2, `git status` vazio). A mesma leitura em `bin/forge-atualizar:65` lista o arquivo como não salvo e sugere `forge desfazer`. Regressão contra a main.
- A2 (recomendado) CHANGELOG.md:7 · A seção 0.50.7, que o `release.yml` publica como notas da versão, não cita o A1 nem o contorno; o aviso está só no corpo do PR 1775, que quem atualiza não recebe. Se a versão sair com o A1, a entrada é condição.
- A3 (recomendado) bin/forge_versoes.py:512 · O `git config --show-scope` só existe a partir do git 2.26; em git anterior, a leitura do estado falha e a atualização para sempre, sem dizer a versão mínima. Lido, não reproduzido.
- A4 (recomendado) agents/tech-lead.md:18 · O agente manda enviar o parecer; a receita `envio-de-parecer.md`, mudada no #1732, manda parar no commit. O mesmo vale para `qa-engineer.md:19`, `security-engineer.md:16` e `devops-engineer.md:18`. Alinhar os textos.

## Sondas
- S1 · `forge-upgrade <worktree nova e limpa> --simular`, filtro na config do projeto, main · espera: 0 · obtido: 0
- S2 · a mesma entrada na leva 651580df · espera: 0 · obtido: 2, "a cópia de trabalho não está limpa"
- S3 · a mesma entrada sem filtro, na leva · espera: 0 · obtido: 0
- S4 · `mudancas_nao_salvas` do `forge-atualizar` na leva, com filtro · espera: lista vazia · obtido: `['dado.seg']`, e o texto sugere `forge desfazer`
- S5 · `git status` e a S2 de novo · espera: 0 · obtido: 0

## Parecer
Reprovado, só pelo A1. Não achei outro bloqueante na leva nem na marca.

### Por que o A1 barra
- É defeito de comportamento provado, com repro, e não existe na main: pelo `R-REVIEW`, bloqueia. Falhar para o lado seguro e ter contorno baixam a gravidade, mas não o tornam recomendação.
- Está na ferramenta de atualização, o caminho pelo qual o projeto recebe os consertos seguintes. Na abertura automática a worktree nasce nova a cada vez, então a recusa se repete até alguém atualizar à mão (lido em `bin/forge_sempre_atual.py`; a abertura inteira não foi rodada).
- A mensagem orienta mal: com a árvore limpa, o `forge desfazer` oferece reverter o último registro bom. Ele pede confirmação, e o padrão é não.
- O aviso não chega a quem atualiza (A2).

### O que destrava
1. O conserto na leva, com teste, e a revalidação por delta; ou
2. a decisão registrada do dono de publicar com o defeito, mais a entrada no `CHANGELOG.md` com o caso, o contorno (`git status` e repetir), o aviso de não usar o `forge desfazer` e o de que a abertura automática não atualiza esse projeto. O contorno funcionou na S5.

### Marca (lida por inteiro)
- Contra d4b56179 mudam só o `CHANGELOG.md`, as duas `plugin.json` (0.50.6 para 0.50.7), os 65 fragmentos apagados e `tests/mutantes/release-0.50.7.json`. Nenhuma linha de código.
- As 80 entradas da seção 0.50.7 são iguais às dos 65 fragmentos, e o resto do `CHANGELOG.md` não mudou (comparado por script).
- O commit de teste é só o que a mutação pediu: um mutante, que tira a leitura da branch local em `bin/forge-check:9995`. A spec do #1745 passou, no #1760, a provar a ordem entre a local e a da `origin`, e a guarda ficou sem mutante contra a main. A mutação do CI passou.

### Corpo do PR 1775
- A lista traz os 65 PRs do git, sem falta nem repetição, e os 19 com o rótulo `afrouxa-regra` são os do GitHub. O #1729 entrou na tabela, e o segundo teste retirado do #1713, na de testes.
- Dois textos a corrigir na próxima edição: a linha do rótulo, no fim, ainda fala em três afrouxamentos, e a tabela traz quatro; e a frase que começa com "Extensão desse filtro" está truncada.

## Regras afrouxadas da versão
- afrouxamento real: sim

Quatro pontos, já na develop; a marca em si não afrouxa nada. O PR para a main precisa do rótulo do dono, posto depois do último push.

| PR | Onde | O que muda | afrouxamento real |
|---|---|---|---|
| #1710 | `bin/forge-check`, `bin/forge_erros.py` | lê pedido de até 2.000.000 bytes, antes 1 MiB; volta sozinho depois de 10/01/2027 | sim, com prazo; decisão do dono de 21/12 |
| #1715 | `docs/regras/R-TETO.md`, `tests/config.json` | sai "uma de cada vez", entra "pela carga e memória"; a suíte inteira segue uma por vez | sim, no texto; decisão de 05/12, por delegação do dono |
| #1726 | `hooks/vigia.py` | avisa menos dentro de repositório aninhado registrado | sim; autorizado pelo dono em 24/12 |
| #1729 (um ponto) | `bin/forge-check` | o `commit` e o `push` da área de controle não rodam mais os ganchos do git dela | sim; sem efeito na área da fábrica, onde a pasta de ganchos não existe |
| #1713, #1723, #1734, #1735, #1689 | `hooks/_comum.py`, `pre-push`, workflows, `bin/forge_pareceres.py` | protegidos; mesma recusa ou recusa maior | não |
| #1716, #1725, #1729 (o resto), #1739, #1744 | `bin/forge-check` | mais recusas | não |
| #1736, #1740, #1745 | `bin/forge-check` | leitura do git em lote, com a mesma resposta | não |
| #1721, #1731, #1719, #1766 | `bin/forge-fechar`, `bin/forge_controle.py`, testes | mais recusas; os testes seguem exigindo a recusa | não |
| #1724, #1756 | `bin/forge-upgrade`, `bin/forge-voltar-versao` | concluem com submódulo só em outro commit | muda recusa; não é regra protegida |
| #1704, #1741, #1746 | `bin/forge-testes` | plano dirigido no envio local; o CI roda tudo | não é regra protegida |

A tabela do corpo bate com a leitura antecipada do diff.

### Testes e CI
- ci: 651580df5ed639b229119a9131a09946a14e83d8 verde
  Run 51836391978: suíte 10/10, instalação, mutação da spec do diff, passos e verificações longas em pass; catraca em pass (run 51836391956). É contra a develop.
- Não verificado: a catraca contra a main não terminou aqui em 165 s; a prova contra a main será o CI do PR para ela. Suíte e mutação não foram rodadas à mão, nem o `forge atualizar` de ponta a ponta.
