---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.6
branch: melhoria/release-0.50.6
commit: 888ca01e1a2a4c4a60f099b2f1baaba6c12cb66a
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: leva da 0.50.6 contra a main (v049 E1.3604, PR 1697)

Aprovado para a promoção. Nenhum achado crítico, alto ou médio trazido pela leva, nenhum bloqueante aberto nos PRs dela e nenhuma guarda enfraquecida. A1 a A5 são de severidade baixa ou informativa e não exploráveis. A6 e A7 são de severidade alta e já estão na main (0.50.5): a leva não os cria nem os piora, e eles não seguram a promoção. O detalhe técnico dos dois foi retirado deste texto porque o repositório é público e o conserto ainda não saiu.

Lido: `origin/main..52ec878d`, com a main em 7fd066e496bdd286dbb86c7c84f5de040c1b13d8. São 20 PRs novos para a main e o commit da marca. Depois dela, o commit 888ca01e1, só com notas do `CHANGELOG.md`.

Gatilhos: CI/CD (`.github/workflows/release.yml`), segredos e configuração (migração que lê o settings do projeto), controles do Forge (`bin/forge-check`, em `PROTEGIDOS` de `tests/catraca.py`)

- ci: 888ca01e1a2a4c4a60f099b2f1baaba6c12cb66a verde

## Revalidação (v049 E1.3634, PR 1698)
- **Delta desde a marca:** `git diff --name-status 52ec878d 888ca01e1` traz só o `CHANGELOG.md` e os quatro pareceres `release-0.50.6.md` (`docs/reviews/`, `docs/qa/`, `docs/security/`, `docs/devops/`). Nenhuma linha de código muda.
- **Nota do denyWrite (E1.3465): verdadeira.** Os dois nomes, o arquivo e a chave são os da migração (`migrations/0.50.5/migrar:16`). A migração não se repete: de 0.50.5 para 0.50.6, `migracoes_pendentes` de `bin/forge-upgrade` devolve lista vazia (chamada aqui). E não há aviso: o upgrade e o doutor não conferem essas entradas.
- **Suficiente para quem já atualizou?** Sim: diz quem confere, onde, o quê e o que fazer.
- **O que a nota não cobre:** quem ligou o sandbox só no `.claude/settings.local.json` tem a instrução em `migrations/0.50.5/LEIA.md`. Projeto novo ainda nasce sem as duas entradas (`templates/projeto/.claude/settings.json:38`); isso está no corpo do PR 1697 e no A1 do parecer de devops, e depende do patch que o dono aplica. Já era assim na 0.50.5.
- **Nota da espera (E1.3494): verdadeira.** `ESPERA_AUTOMATICA = False` em `bin/forge-copia:673`, com o mesmo valor na main, e a chamada em `instalar` depende dela.
- **CI de 888ca01e1:** tudo verde, menos `bateria (pareceres)` e `bateria`. A primeira recusou os pareceres, que ainda citavam outro commit; a segunda só falha por causa da primeira.
- **O que mudou aqui:** o `commit:`, a linha do CI e o A3, resolvido em parte pela nota. O veredito, as severidades e os outros achados não mudam.

## Achados
- A1 (recomendado) bin/forge-changelog:41 · não explorável: já existia. Faltam na lista de guarda caminhos que a catraca protege; `sem-guarda-cabe` dá rc 0 para `tests/neutralidade.py`, `.github/CODEOWNERS` e `.github/dependabot.yml` (reproduzido). Não atinge a 0.50.6, que sai sem a marca.
- A2 (recomendado) bin/forge-testes:1423 · não explorável: a fotografia do `--regerar` não vê `config.worktree` nem `info/attributes`. O gerador já roda com a conta do autor; é defesa em profundidade.
- A3 (recomendado) migrations/0.50.5/LEIA.md:10 · não explorável: projeto que gravou a 0.50.5 só com o aviso segue sem as duas entradas no denyWrite, e nenhuma ferramenta avisa. O CHANGELOG da 0.50.6 agora diz o que conferir e onde; falta o aviso de ferramenta.
- A4 (recomendado) bin/forge-upgrade:201 · não explorável: a saída da migração que falha vai crua ao terminal; só a da que deu certo passa pelo filtro. Nas migrações de hoje não achei texto do projeto nessa mensagem. Por leitura.
- A5 (recomendado) bin/forge_versoes.py:552 · não explorável: a v0.50.5 não tem tag no remoto, então não há volta para ela, e o `forge atualizar` não avisa antes. Falha sem mexer no projeto. Por leitura, não ensaiado.
- A6 (recomendado) bin/forge-check:666 · Severidade alta. Explorável hoje, com locale UTF-8; reproduzido. Já existia na main e fora do delta: não segura a promoção. Detalhe retirado (repositório público, conserto não publicado); está no controle, `docs/kanban/guardados-0507-seguranca-2.md`.
- A7 (recomendado) bin/forge-check:644 · Severidade alta do git 2.54 em diante. Por leitura; execução não provada. Já existia na main e fora do delta: não segura a promoção. Detalhe retirado pelo mesmo motivo do A6; está no controle, no mesmo arquivo.

## Sondas

## Detalhe dos achados
A1 a A5 são os achados S1 a S5 da leitura antecipada (`docs/kanban/leva-0506-seguranca.md`), conferidos de novo no código da marca. Dono de todos: `tech-lead`. Esforço P.

| Achado | Severidade | Correção mínima | Destino em `docs/kanban/ideias.md` |
|---|---|---|---|
| A1 | baixa | somar à constante e à ADR 0021 (item 3): `tests/neutralidade.py`, `.github/dependabot.yml`, `.github/CODEOWNERS`, `.github/rulesets/`, `.github/pareceres-lista-fechada.json`, `templates/projeto/.github/` e `templates/projeto/.forge/` | CAMINHOS-DE-GUARDA-AINDA-FALTAM, sem os quatro caminhos de `.github/` |
| A2 | baixa | incluir os dois arquivos do diretório comum e o `config.worktree` da worktree atual | REGERAR-NAO-VE-CONFIG-WORKTREE |
| A3 | baixa | o doutor avisar da falta, ou um passo idempotente na próxima migração | MIGRACAO-0505-SO-COM-AVISO |
| A4 | informativa | passar a saída da falha pelo mesmo filtro | sem cartão ainda |
| A5 | baixa, disponibilidade | conferir a tag da versão atual antes de trocar o plugin; publicar ou não a v0.50.5 é decisão do dono | ATUALIZAR-SEM-CONFERIR-A-VOLTA |
| A6 | alta | retirada; está no controle | tem cartão |
| A7 | alta no git 2.54 em diante | retirada; está no controle | tem cartão |

- **A1, caminho:** quem roda a release teria de pedir a marca "sem guarda" numa versão que só mexa nesses arquivos, e o dono vê a linha no PR para a main. Na mesma sonda, `bin/ação` também deu rc 0, por causa do nome com acento; já está em GUARDA-TOCADA-NOME-COM-ACENTO.
- **A3, efeito:** nesse projeto o agente ainda pode forjar os dois arquivos que a guarda de versão lê. É o estado de antes da migração, não uma perda desta leva.

### A6 e A7: o risco existe, o detalhe foi retirado
- **Por que falta texto aqui:** este repositório é público e o conserto dos dois ainda não foi publicado. O caminho do ataque, a sonda e o conserto ficam em `docs/kanban/guardados-0507-seguranca-2.md`, no controle, que é privado.
- **Já existe na main?** Sim, os dois. O código afetado é igual na 0.50.5.
- **A leva piora algo?** Não. O diff dela não toca o código afetado.
- **Segura a promoção?** Não. Quem usa a 0.50.5 já está exposto do mesmo modo, e segurar a 0.50.6 não protege ninguém; só atrasa as guardas que ela traz. Pela `R-SEGURANCA` (G1.2), achado novo fora do delta vira cartão. A severidade pede a correção do A6 na próxima versão, antes de item de melhoria, e a do A7 antes de o git das máquinas chegar ao 2.54.

## O que a leitura antecipada deixou de fora
- **Marca (52ec878d), por inteiro:** só o `CHANGELOG.md`, as duas `plugin.json` (0.50.5 para 0.50.6) e os 20 fragmentos apagados. Nenhuma linha de código e nenhum "Guarda: não".
- **Commit 84f8f617f (PR 1695), posterior ao parecer de segurança dele:** só `tests/test_forge.py`. A suíte interna do teste da isca apagava a foto do config comum tirada pela guarda; agora não apaga, e um teste novo suja um config temporário antes e depois e exige a acusação. Aperta. Rodado aqui, OK.
- **As 27 specs de mutação novas:** lidas em resumo (trecho trocado, teste e guarda). Cada uma sabota uma guarda do código novo e aponta um teste; nenhuma traz isenta.
- **Os 20 pareceres de segurança, agora no texto inteiro:** todos aprovados, sem bloqueante e sem risco aceito. Os 18 recomendados abertos têm cartão em `ideias.md`. Nenhum bloqueante ficou sem destino.
- **PR 1689:** fora deste head e deste parecer.

## O conjunto
- **Publicação:** o `release` só roda com o job `testes` em success, que exige a prova da árvore ou as 10 partes e o teto verdes. Só ele tem `contents: write`; a suíte roda sem token, e as ações seguem fixadas por SHA. O passo da tag não mudou.
- **Marca "sem guarda" com a v0.50.5 ausente:** a tag anterior passa a ser a v0.50.4 e o diff cobre as duas versões; falha para o lado seguro.
- **`deps --selar`:** quem lê e quem grava a âncora usam a mesma função para o id. Vencer ou repetir só leva a apagar, nunca a promover; o apagar é por descritor, sem seguir link. A espera automática segue desligada.
- **`forge-fechar --limpar`:** a leitura nova vê mais que a antiga, e erro em qualquer passo mantém o clone.
- **`forge-check`:** o arquivo de etapas grava com `fsync` antes de o pedido perder linhas; nenhum portão muda.
- **`forge-init`:** nenhuma chamada do interpretador ficou sem o modo isolado.

## Afrouxamento
afrouxamento real: não

A `tests/catraca.py --modo regras --base origin/main` sai 1 com três itens (`release.yml`, `bin/forge-check` e o teste do PR 1692). Por isso o PR para a main precisa do rótulo do dono, aplicado depois do último push.

| PR | O que muda na regra | Afrouxa? |
|---|---|---|
| 1675 | `bin/forge-check`: divide o arquivo de etapas fechadas; falha ao gravar não tira nada do pedido | não |
| 1679 | `bin/forge-copia` e teste: mesmas recusas; muda o que se apaga | não |
| 1684 | `release.yml`: mesma suíte em 10 partes, com o teto na soma | não |
| 1692 | teste do teto: a asserção trocada proíbe mais; medida e veredito iguais | não |
| 1678, 1680, 1681, 1682, 1683, 1694, 1696 | somam uma recusa ou guarda | não, aperta |
| 1669, 1685 | âncora por projeto e prazo para apagar; nada passa a ser aceito | não |
| 1687 | tira a base do PR só dos processos de teste; a catraca real roda em outro job | não |
| 1688, 1690 | texto de saída, com filtro | não |
| 1686, 1691, 1693, 1695 | só testes, sem asserção perdida | não |

A tabela do corpo do PR diz o mesmo. Os outros seis testes de valor trocado que a catraca pede para conferir (três da migração 0.50.5 e três do `release.yml`) também não afrouxam: os da migração passam a exigir a parada, e os do workflow acompanham os jobs novos.

## Limites
- **Não sondado:** o que dependia da sonda recusada pelo hook na leitura antecipada, que citava um arquivo de configuração em vigor. Não a refiz.
- **A6 e A7:** não ensaiei o caso de ponta a ponta fora do sandbox, nem o A7 num git 2.54.
- O `release.yml` novo nunca rodou no GitHub; a primeira execução será a da 0.50.6. O grafo dos jobs foi conferido por leitura e pelos testes.
- O CI deste head tem a develop como base. A suíte com a base main só se conhece no PR para a main.
- Dos testes existentes alterados, li aqui os sete de valor trocado, `tests/ambiente_git.py` e o 84f8f617f. O resto vale pela leitura antecipada, pelos pareceres dos PRs e pela catraca.
- Volta de versão, atualização de ponta a ponta e abertura automática não foram ensaiadas.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

- **CI da marca (52ec878d):** runs 51472807987 e 51472807954, `headSha` igual e `success`: suíte 10 de 10, instalação, mutação das specs do diff e catraca.
- **CI de 888ca01e1:** runs 51486359501 e 51486359460, `headSha` igual: suíte 10 de 10, instalação, mutação das specs do diff e catraca verdes; `bateria (pareceres)` e `bateria` em falha, pelo motivo dito na revalidação.
- **Rodado na marca:** 72 testes, OK (`FerramentaSemGitHerdado`, `SuiteEmPartesNaRelease`, `SaidaDaMigracao`, `tests/test_changelog_guarda.py` e `tests/test_migracao_0_50_5.py`), a catraca contra a main e a sonda do A1 em repositório temporário. Suíte e mutação não rodaram aqui.
- **Lacuna:** varredor de segredos e analisadores de workflow não estão no PATH. O diff de `bin/`, `scripts/`, `migrations/` e `.github/`, lido por inteiro, não traz credencial nem dependência nova.
