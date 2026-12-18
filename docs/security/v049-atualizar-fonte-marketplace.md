---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-fonte-marketplace
commit: 5cc1a74ff3f0cc72fb4b9f6f849b8fc8fad76cba
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049 (E1.2798), forge atualizar concilia a fonte da marketplace (PR 1588)

Primeira rodada, diff inteiro contra a develop (base 549cf8cf, 6 commits, 9 arquivos), lido na cópia `forge-copia clone --revisao`. Depois do Revisar-sha a branch só tem o parecer de review (2fbbac8e).

- ci: 5cc1a74ff3f0cc72fb4b9f6f849b8fc8fad76cba verde
- afrouxamento real: não (pular o `add` com o plugin do usuário já na versão não tira guarda: a prova é o `installed_plugins.json` do usuário, que o agente não grava; o forge-init fica mais estrito)

`gh pr checks` no Revisar-sha: suíte 10/10, instalação, bateria (passos, pareceres, verificações longas, python 3.14), mutação (lista e as 4 specs do diff), teto de pulados, catraca e catraca (conferência) em pass. Rodado à mão: `tests.test_forge_atualizar_extra_marketplaces`, 20 testes, OK.

## Gatilhos
Gatilhos: segredos-e-configuracao (`extraKnownMarketplaces` no settings do usuário e do projeto; `bin/forge-init`, `bin/forge-atualizar`), codigo-executado-fora-do-sandbox (`forge atualizar`, `forge-init`, `forge adotar`).

## Conferido contra `staging/seg-versao-nao-trava/ataques.md`, seção PR-4
- V4.1: cumpre. `nota_do_projeto` (`bin/forge-atualizar:190`) só lê e compara; o `add` e o comando da mensagem usam o `alvo` de `marketplace_declarada` (`bin/forge-atualizar:129`), nunca a fonte do projeto; o settings do usuário fica byte a byte igual (teste `test_mensagem_traz_o_comando_unico_com_a_fonte_fixada_e_nao_escreve_o_settings`).
- V4.2: comparação por campos (`bin/forge-atualizar:156-180`): host exato, dono/repositório exatos, `ref` com `main` por padrão; prefixo, caixa, host parecido, `.git/` e `{source: url}` dão diferente. Falha só o `autoUpdate` (A3).
- V4.3: não cumpre (A1, A2).
- V4.4: cumpre. `plugin_do_usuario_na_versao` (`bin/forge-atualizar:203`) lê só o escopo do usuário; o `.forge/versao` não prova nada (teste `test_versao_do_forge_versao_do_projeto_nao_prova_nada`).
- V4.6: cumpre. O comando leva a URL fixada com `.git` e `#v<nova>` (`bin/forge-atualizar:144`); a URL passa por `url_valida` (só `[A-Za-z0-9._~/-]`), sem metacaractere de shell no texto que o dono cola.
- V4.5 fora deste PR por decisão do pedido: a URL do comando ainda pode vir de `FORGE_REPO_URL`.

## Achados
- A1 (bloqueante) bin/forge-init:100 · V4.3 só olha o último componente: com `<projeto>/.claude` link para `~/.claude`, `is_symlink` dá falso e `O_NOFOLLOW` não vale para diretório; forge-init (e forge adotar) mescla o modelo no settings do usuário (S1).
- A2 (bloqueante) bin/forge-init:183 · com `--forcar`, o settings que é link cai no `preencher` (e no `pop("sandbox")` seguinte), que abre seguindo o link: o settings do usuário é trocado inteiro pelo modelo, hooks e permissões dele somem (S2). A guarda de V4.3 só cobre `mesclar_settings`.
- A3 (recomendado) bin/forge-atualizar:174 · V4.2: o `autoUpdate` é lido dentro de `source`, mas no settings ele é irmão de `source` (como no modelo do projeto); usuário `autoUpdate: true` e projeto `false` saem "mesma fonte" (S3). O teste e o mutante fixam o nível errado.
- A4 (recomendado) bin/forge-atualizar:185 · `_fonte_no_settings` lê o settings do projeto, que entra por PR, com `read_text` sem teto e seguindo link: link para `/dev/zero` derruba o forge atualizar com MemoryError (S4). Use `fv._ler_limitado` (arquivo regular, sem link, com teto).

## Sondas
- S1 · `<p>/.claude` link para `<home>/.claude`; o Python de `mesclar_settings` (bin/forge-init:95-119) com `modelo <p>/.claude/settings.json tudo 0` · espera: recusa, settings do home igual · obtido: rc=0, settings do home ganhou as chaves do modelo
- S2 · `<p>/.claude/settings.json` link para `<home>/.claude/settings.json`; `HOME=<home> forge-init --nome Demo --sem-sandbox --forcar <p>` · espera: recusa, settings do home igual · obtido: rc=0, "criado .claude/settings.json", settings do home trocado pelo modelo

## Detalhe dos achados
**A1** (alta). Evidência: `bin/forge-init:100` testa `destino.is_symlink()` e `:117` abre com `O_NOFOLLOW`; os dois só valem para o último componente, e `:116` (`mkdir(parents=True, exist_ok=True)`) aceita o `.claude` que é link. Caminho: quem tem PR mesclado no projeto (Q2 do ataques.md) troca a pasta `.claude` por um link (o git guarda link; relativo, `../../.claude` serve para projeto em `~/<pasta>/<projeto>`). O dono roda `forge-init` ou `forge adotar` (`bin/forge-adotar:312`, que roda o forge-init num repositório que não é dele), e as chaves do modelo (`extraKnownMarketplaces`, `enabledPlugins`, permissões, `agent`) entram no `~/.claude/settings.json`, que vale para todos os projetos da máquina. O mesmo vale para o `settings.local.json` (`bin/forge-init:168`). Correção mínima: antes de ler ou gravar, recusar se `<projeto>/.claude` ou o arquivo forem link, ou se o `realpath` do destino não estiver dentro do `realpath` do projeto; depois do `open`, `fstat` com `S_ISREG` e o mesmo dono (o que V4.3 pede). Teste com o `.claude` link para um HOME fingido. Esforço P. Dono: devops-engineer.

**A2** (alta). Evidência: `bin/forge-init:172` só manda para `mesclar_settings` sem `--forcar`; com ele, o laço chega a `:182-183` (`mkdir -p` e `preencher`, que faz `open(alvo, "wb")` em `:84`, seguindo link) e, sem sandbox, a `:191` (`open(sys.argv[1], "w")`). Caminho: o mesmo link de A1 no arquivo; o dono roda `forge-init --forcar` para refazer o projeto e perde o próprio settings do usuário (hooks, permissões, env), trocado pelo modelo. Correção mínima: a mesma checagem de A1 (nenhum componente link, destino dentro da raiz, arquivo regular) em toda escrita do forge-init sob `.claude/`, isto é, em `mesclar_settings`, `preencher` e no `pop("sandbox")`; o mais simples é uma checagem só no começo do laço para `alvo`. Teste: `--forcar` com o arquivo link e com o `.claude` link. Esforço P. Dono: devops-engineer.

**A3** (baixa). Evidência: `bin/forge-atualizar:174` lê `fonte.get("autoUpdate")`, e `:185` passa só `[...]["source"]`; em `templates/projeto/.claude/settings.json` o `autoUpdate` fica ao lado de `source`. Os casos de `tests/test_forge_atualizar_extra_marketplaces.py:120` e `:123` põem o `autoUpdate` dentro de `source`. Caminho: só a nota de texto erra (diz "não é ele que barra a troca"); nada é gravado nem instalado por ela, por isso não bloqueia. Correção: passar a entrada inteira (fonte e `autoUpdate`) à comparação e mudar o teste e o mutante para o nível real. Esforço P. Dono: devops-engineer.

**A4** (baixa). Evidência: `bin/forge-atualizar:185` usa `Path.read_text` no `<projeto>/.claude/settings.json`. Caminho: Q2 commita o arquivo como link para `/dev/zero`; quando o usuário tem fonte divergente, `forge atualizar` lê sem fim, esgota a memória e cai com rastro (sonda com `ulimit -v`). Fica na máquina do dono e se desfaz ao remover o link. Correção: `fv._ler_limitado(caminho, fv.LIMITE_INSTALADOS)` ou um teto próprio. Esforço P. Dono: devops-engineer.

Sondas fora do bloco (provam recomendados): S3, `nota_do_projeto` com `{"source": {github dono/Forge}, "autoUpdate": true}` no usuário e `false` no projeto, obtido "declara a mesma fonte"; S4, `<p>/.claude/settings.json` link para `/dev/zero`, `nota_do_projeto` com `ulimit -v 600000`, obtido `MemoryError`. Todas em HOME e projeto fingidos no scratchpad, sem rede.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais em Python e bash. Não usadas: `gitleaks`, `osv-scanner`, `zizmor` (o diff não traz workflow, dependência nem segredo).
