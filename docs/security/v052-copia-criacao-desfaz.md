---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: 0463cbc284cde191867a02c1a6d3468ca0a8158e
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1241 (PR 2010, volta 3)

Reprovado por um defeito reproduzido: com os hooks desligados pela configuração (`core.hooksPath=/dev/null`), a criação por worktree falha (A5). Nos casos testados, a ferramenta não rodou arquivo de hook que o git não rodaria. A correção proposta cabe na mesma linha e resolve também o A6.

Gatilhos: nenhum da lista (`R-SEGURANCA`).

Delta lido: `bin/forge-copia`, de `7e038abfcf10324ce3304c09698dd39d70fa2d14` a `0463cbc284cde191867a02c1a6d3468ca0a8158e`, com os testes e as specs de mutação dele.

- ci: 0463cbc284cde191867a02c1a6d3468ca0a8158e verde

## Achados
- A5 (bloqueante) bin/forge-copia:235 · reproduzido: com `core.hooksPath=/dev/null`, a forma usual de desligar hooks, a criação por worktree sai 1 e se desfaz; o `git worktree add` e a volta 2 criam a cópia. A forma absoluta do caminho falha no git.
- A6 (recomendado) bin/forge-copia:235 · reproduzido: se o `post-checkout` é um link, o arquivo certo roda, mas recebe em `$0` o nome do alvo; pelo git, recebe `post-checkout`. O despachante que escolhe a ação pelo próprio nome erra a ação.
- A4 (recomendado) bin/forge-copia:414 · não explorável: segue como na volta 2, na etapa E900.1030: a parada apaga o registro de outra worktree que tomou o mesmo nome durante a instalação; os arquivos e a branch dela ficam.

## Sondas
- S1 · git config core.hooksPath /dev/null; forge-copia worktree <destino> --branch melhoria/n --instalar · espera: rc=0 e a cópia criada, como no git worktree add · obtido: rc=1, "Invalid path '/dev/null/post-checkout': Not a directory", e a criação desfeita

## Detalhe dos achados
- **A5, severidade baixa em segurança, defeito de funcionamento.** Esforço P. Dono: autor do `bin/forge-copia`.
  - Causa: `git rev-parse --path-format=absolute` resolve o caminho inteiro e falha quando um trecho dele não é pasta. O `|| exit 1` trata isso como hook desconhecido e a criação se desfaz.
  - Efeito: quem desliga os hooks não cria cópia por worktree. Falha fechada: nada roda e nada fica pela metade.
  - Correção mínima, na mesma linha: pedir o caminho sem a forma absoluta e completá-lo com a pasta atual: `h=$(git rev-parse --git-path hooks/post-checkout) || exit 1; case $h in /*) ;; *) h=$PWD/$h;; esac;`. Falta o teste do caso.
  - A correção foi ensaiada fora do repositório, em quatro casos: hooks desligados, hook que é link, chamada de subpasta e configuração própria da worktree. Em todos, o resultado foi o do git: o mesmo arquivo, ou nenhum. Na subpasta, `$0` traz `sub/../` no meio, com o mesmo nome final.
- **A6, severidade baixa.** Mesma causa e mesma correção. Sem ganho para um atacante: quem cria o link já escolhe o que roda.
- **A4.** O delta não toca o desfazer; o estado não mudou.

## Respostas às perguntas
1. **Qual hook roda?** O de quem chamou, e não o da branch nova. Conferido contra o `git worktree add` com caminho relativo (da raiz e de subpasta), pasta de hooks que é link, link quebrado, caminho com espaço, valor vazio, configuração do ambiente e configuração própria da worktree que chama. Em todos rodou o mesmo arquivo, ou nenhum.
2. **Com que ambiente e pasta?** Na cópia nova, com os mesmos argumentos, sem `GIT_DIR` nem `GIT_WORK_TREE`. Fora o `$0` do A6, a única diferença vista foi o `OLDPWD`, que o git herda e aqui é a pasta de quem chamou; sem efeito de segurança.
3. **Algo da branch nova roda?** Só o que o git já rodava: com pasta de hooks relativa, o `post-index-change` da branch nova roda nos dois.
4. **O desfazer apaga o que é de outro?** Nada mudou no delta: restam o A4 e o limite que o PR declara. O hook que falha, ou é parado no meio, desfaz a criação.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma recusa saiu e nenhuma regra protegida mudou; o hook do projeto, que a volta 2 deixava de chamar em alguns casos, volta a ser chamado. Risco: nenhum controle mais fraco.

## Provas
- `tests.test_copia_criacao_desfaz` na cópia de revisão: 45 testes, `OK`.
- Sondas próprias em repositórios fictícios, comparando o git, a volta 2, este commit e a correção ensaiada.
- Suíte e mutação: verdes no CI do commit revisado; só segue pendente o status que espera os pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas e o teste do diff. Suíte e mutação só no CI.
