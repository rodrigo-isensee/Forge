---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.6
branch: melhoria/release-0.50.6
commit: 52ec878db203e8b66166cac40716a46fd0a686af
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: leva da 0.50.6 contra a main (v049 E1.3604, PR 1697)

Aprovado para a promoção. Nenhum achado crítico, alto ou médio trazido pela leva, nenhum bloqueante aberto nos PRs dela e nenhuma guarda enfraquecida. A1 a A5 são de severidade baixa ou informativa e não exploráveis. A6 e A7, novos nesta revalidação, são de severidade alta e já estão na main (0.50.5): a leva não os cria nem os piora, e eles não seguram a promoção.

Lido: `origin/main..52ec878d`, com a main em 7fd066e496bdd286dbb86c7c84f5de040c1b13d8. São 20 PRs novos para a main e o commit da marca.

Gatilhos: CI/CD (`.github/workflows/release.yml`), segredos e configuração (migração que lê o settings do projeto), controles do Forge (`bin/forge-check`, em `PROTEGIDOS` de `tests/catraca.py`)

- ci: 52ec878db203e8b66166cac40716a46fd0a686af verde

## Revalidação (v049 E1.3617, PR 1698)
- **Delta desde a marca:** `git diff --name-status 52ec878d..eac9697b` traz só quatro arquivos novos, os pareceres `docs/reviews/`, `docs/qa/`, `docs/security/` e `docs/devops/release-0.50.6.md`. Depois de eac9697b, só o de review e o de devops mudaram. A develop em 8eb3ce53 tem a mesma árvore de eac9697b, e a main segue em 7fd066e4.
- **O que mudou aqui:** o `pedido:`, que a promoção procura; A6 e A7, com o resumo e os limites que falam deles. O veredito, A1 a A5 e as tabelas de antes não mudam.

## Achados
- A1 (recomendado) bin/forge-changelog:41 · não explorável: já existia. Faltam na lista de guarda caminhos que a catraca protege; `sem-guarda-cabe` dá rc 0 para `tests/neutralidade.py`, `.github/CODEOWNERS` e `.github/dependabot.yml` (reproduzido). Não atinge a 0.50.6, que sai sem a marca.
- A2 (recomendado) bin/forge-testes:1423 · não explorável: a fotografia do `--regerar` não vê `config.worktree` nem `info/attributes`. O gerador já roda com a conta do autor; é defesa em profundidade.
- A3 (recomendado) migrations/0.50.5/LEIA.md:10 · não explorável: projeto que gravou a 0.50.5 só com o aviso segue sem as duas entradas no denyWrite, e nenhuma ferramenta avisa. Só o LEIA e o corpo do PR mandam conferir à mão. Por leitura.
- A4 (recomendado) bin/forge-upgrade:201 · não explorável: a saída da migração que falha vai crua ao terminal; só a da que deu certo passa pelo filtro. Nas migrações de hoje não achei texto do projeto nessa mensagem. Por leitura.
- A5 (recomendado) bin/forge_versoes.py:552 · não explorável: a v0.50.5 não tem tag no remoto, então não há volta para ela, e o `forge atualizar` não avisa antes. Falha sem mexer no projeto. Por leitura, não ensaiado.
- A6 (recomendado) bin/forge-check:666 · Explorável hoje, já existia na main e fora do delta: com locale UTF-8, a leitura das chaves não acha filtro nem driver de merge de nome fora do UTF-8, e o programa da config da cópia roda no `status`, no `diff` e no `merge-tree` (reproduzido, git 2.53).
- A7 (recomendado) bin/forge-check:644 · Já existia na main e fora do delta: o `GIT_FILTRO` não lista `hook.<nome>.event`. Do git 2.54 em diante, o gancho escrito na config da cópia rodaria apesar do `core.hooksPath=/dev/null`. Por leitura; aqui o git é o 2.53 e a execução não foi provada.

## Sondas

## Detalhe dos achados
A1 a A5 são os achados S1 a S5 da leitura antecipada (`docs/kanban/leva-0506-seguranca.md`), conferidos de novo no código deste head. Dono de todos: `tech-lead`. Esforço P.

| Achado | Severidade | Correção mínima | Destino em `docs/kanban/ideias.md` |
|---|---|---|---|
| A1 | baixa | somar à constante e à ADR 0021 (item 3): `tests/neutralidade.py`, `.github/dependabot.yml`, `.github/CODEOWNERS`, `.github/rulesets/`, `.github/pareceres-lista-fechada.json`, `templates/projeto/.github/` e `templates/projeto/.forge/` | CAMINHOS-DE-GUARDA-AINDA-FALTAM, sem os quatro caminhos de `.github/` |
| A2 | baixa | incluir os dois arquivos do diretório comum e o `config.worktree` da worktree atual | REGERAR-NAO-VE-CONFIG-WORKTREE |
| A3 | baixa | o doutor avisar da falta, ou um passo idempotente na próxima migração | MIGRACAO-0505-SO-COM-AVISO |
| A4 | informativa | passar a saída da falha pelo mesmo filtro | sem cartão ainda |
| A5 | baixa, disponibilidade | conferir a tag da versão atual antes de trocar o plugin; publicar ou não a v0.50.5 é decisão do dono | ATUALIZAR-SEM-CONFERIR-A-VOLTA |
| A6 | alta | ler as chaves com `LC_ALL=C` só nessa chamada do git; teste com nome fora do UTF-8 em locale UTF-8, no filtro e no driver de merge | sem cartão ainda |
| A7 | alta no git 2.54 em diante | somar `hook[.].*[.]event` ao `GIT_FILTRO` e tirar o `fetch` do `GIT_SEM_FILTRO`; teste das opções montadas em qualquer git | GIT-FILTRO-NAO-ZERA-GANCHO-DA-CONFIG |

- **A1, caminho:** quem roda a release teria de pedir a marca "sem guarda" numa versão que só mexa nesses arquivos, e o dono vê a linha no PR para a main. Na mesma sonda, `bin/ação` também deu rc 0, por causa do nome com acento; já está em GUARDA-TOCADA-NOME-COM-ACENTO.
- **A3, efeito:** nesse projeto o agente ainda pode forjar os dois arquivos que a guarda de versão lê. É o estado de antes da migração, não uma perda desta leva.

### A6 e A7: filtro do git que deixa passar programa da config
- **Caminho de ataque dos dois:** quem grava a config de uma cópia (o agente no sandbox, ou uma pasta recebida pronta) põe ali o programa. O Forge roda git nessa cópia fora do sandbox, por exemplo no `status` de `hooks/vigia.py:489`, e o programa sai com o acesso do dono. O trecho do hook é por leitura; a sonda chamou a função `git()` que ele usa.
- **A6, prova:** repositórios de brinquedo, com isca que só cria um arquivo, na main (7fd066e4) e na marca (52ec878d), com o mesmo resultado nas duas.

| Nome do filtro ou driver | Locale | `status` e `diff` | `merge-tree` |
|---|---|---|---|
| ASCII | UTF-8 | não roda | não roda |
| com acento, em UTF-8 | UTF-8 | não roda | não medido |
| com byte fora do UTF-8 | UTF-8 | **roda** | **roda** |
| com byte fora do UTF-8 | C | não roda | não medido |

- **A6, correção ensaiada:** numa cópia descartável, com `LC_ALL=C` só na leitura das chaves, nada rodou em nenhuma das linhas com locale UTF-8.
- **A7, o que se provou:** a chave `hook.<nome>.event` chega ao git e não entra na lista das zeradas, na main e na marca.
- **Mesma lacuna, só por leitura:** `bin/forge-fechar:159` e `bin/forge_pareceres.py:26` leem as chaves do mesmo jeito.
- **Já existe na main?** Sim, os dois. As linhas do filtro são iguais na 0.50.5.
- **A leva piora algo?** Não. `hooks/`, `bin/forge_pareceres.py` e `bin/forge_git.py` são idênticos aos da main, e o diff de `bin/forge-check` só toca o arquivo das etapas. No `forge-fechar`, o `--limpar` já rodava `status` no mesmo clone; as leituras novas são `ls-tree` e `hash-object --no-filters`.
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
- **A6 e A7:** não ensaiei o hook de ponta a ponta fora do sandbox, nem o gancho pela config num git 2.54.
- O `release.yml` novo nunca rodou no GitHub; a primeira execução será a da 0.50.6. O grafo dos jobs foi conferido por leitura e pelos testes.
- O CI deste head tem a develop como base. A suíte com a base main só se conhece no PR para a main.
- Dos testes existentes alterados, li aqui os sete de valor trocado, `tests/ambiente_git.py` e o 84f8f617f. O resto vale pela leitura antecipada, pelos pareceres dos PRs e pela catraca.
- Volta de versão, atualização e abertura automática não foram ensaiadas.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

- **CI do head:** runs 51472807987 e 51472807954, `headSha` igual e `success`: suíte 10 de 10, instalação, mutação das specs do diff e catraca. Só os checks que esperam parecer estavam pendentes.
- **Rodado aqui:** 72 testes, OK (`FerramentaSemGitHerdado`, `SuiteEmPartesNaRelease`, `SaidaDaMigracao`, `tests/test_changelog_guarda.py` e `tests/test_migracao_0_50_5.py`), a catraca contra a main e a sonda do A1 em repositório temporário. Suíte e mutação não rodaram aqui.
- **Lacuna:** varredor de segredos e analisadores de workflow não estão no PATH. O diff de `bin/`, `scripts/`, `migrations/` e `.github/`, lido por inteiro, não traz credencial nem dependência nova.
