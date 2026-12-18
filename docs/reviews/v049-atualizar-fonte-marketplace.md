---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-fonte-marketplace
commit: 5cc1a74ff3f0cc72fb4b9f6f849b8fc8fad76cba
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2796), PR 1588, primeira rodada (PR-4 do cartão FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO)

Primeira rodada, diff inteiro `549cf8cf..5cc1a74f` contra a `develop`: `bin/forge-atualizar`, `bin/forge-init`, `bin/forge-testes` (1 linha do MAPA), `changelog.d/v049-atualizar-fonte-marketplace.md`, `tests/test_forge_atualizar_extra_marketplaces.py` e quatro specs em `tests/mutantes/`. Requisitos: E1.2779 (V4.1 a V4.4, V4.6 e V4.7; V4.5 fora) e a seção PR-4 de `staging/seg-versao-nao-trava/ataques.md`.

afrouxamento real: não

## Parecer
Reprovado por um bloqueante: o V4.3 vale só num dos caminhos em que o `forge-init` grava o settings do projeto.

- **V4.4 (versão do escopo do usuário).** `plugin_do_usuario_na_versao` (`bin/forge-atualizar:203`) lê `installed_plugins.json` por `fv.versao_instalada` com um projeto que nunca casa, então só a entrada `scope: user` conta e o `.forge/versao` do projeto não prova nada. Com o plugin em dia, `atualizar` pula `fixar_plugin` e não faz `marketplace add` nem `remove`. Os testes cobrem o par do incidente (rc 0, sem `add`) e o `.forge/versao` forjado (rc 1, caminho de hoje).
- **V4.2 (comparação por campos).** `_partes_da_fonte` (`bin/forge-atualizar:156`) monta (host, dono/repositório, ref, autoUpdate) por campos. O host é exato, a caixa conta, `.git` só no fim e a barra final recusa. `ref` ausente vale `main`. O tipo `url` nunca iguala, e duas fontes indecidíveis não são iguais. A tabela de pares do ataque está inteira no teste, nos dois sentidos.
- **V4.1 (fonte de confiança).** `nota_do_projeto` só lê os dois settings e devolve uma frase. Nada grava o settings do usuário nem faz `add` com a fonte do projeto. O teste confere o settings do usuário byte a byte e que não há `add` nem `remove`.
- **V4.6.** O comando sai de `alvo` (URL com `.git` e `#v<nova>`), nunca da fonte do projeto.
- **V4.3, falha.** O guarda `is_symlink` e o `O_NOFOLLOW` ficaram só em `mesclar_settings` (`bin/forge-init:100`, `:117`). O laço de cópia decide por `[ -e "$alvo" ]` (`:172`, `:179`). Um link pendente ou o `--forcar` caem em `preencher` (`:183`, que grava em `:84` seguindo o link) e no `pop` do sandbox (`:191`). Provado nas sondas S1 e S2: rc 0, arquivo fora do projeto criado ou reescrito. É requisito do item e ataque marcado como bloqueante do PR-4. Sugestão: recusar link em `.claude/settings.json` e `.claude/settings.local.json` antes do laço (`[ -L ]`), com teste do link pendente e do `--forcar` e um mutante por guarda.
- **Mutantes.** As duas specs novas cobrem cada guarda nova de `bin/forge-atualizar` e o guarda do `forge-init`. O CI rodou as quatro specs do diff, todas verdes. As trocas de `de` em `v0475-ci-custo-2.json` e `varredura-divida-3.json` seguem a linha nova do MAPA e mutam o mesmo nome; não enfraquecem nada. No local rodei `ConciliacaoDeFonte`: 12 testes, OK.
- **Tamanho e forma.** São cerca de 70 linhas de produção, abaixo do teto do H1, num comportamento só. O fragmento em `changelog.d/` está presente, e versão e `CHANGELOG.md` ficaram intocados. `R-NEUTRO`: os testes usam `dono/Forge`. Os commits seguem Conventional Commits em português.

- ci: 5cc1a74ff3f0cc72fb4b9f6f849b8fc8fad76cba verde
`gh pr checks 1588` no head: todos `pass` (suíte 10/10, mutação das 4 specs, catraca, instalação); só os jobs de push na develop e a cobertura informativa vêm `skipping`.

## Achados
- A1 (bloqueante) bin/forge-init:179 · V4.3: link simbólico pendente em .claude/settings.json (ou qualquer link com --forcar) passa pelo [ -e ] e cai em preencher (:183, :84) e no pop do sandbox (:191), que gravam seguindo o link fora do projeto (S1, S2). Recuse link antes do laço, com teste e mutante
- A2 (recomendado) bin/forge-testes:233 · o MAPA de bin/forge-atualizar não lista test_forge_atualizar_extra_marketplaces, que testa o grosso deste diff; o teste dirigido do autor não o roda (só entrou na linha do forge-init). Acrescente-o à linha do forge-atualizar
- A3 (recomendado) bin/forge-atualizar:152 · o comando único vem logo depois de "e rode de novo" e pode ser lido como alternativa à troca da fonte; sem trocar ou apagar a entrada, o add volta ao mesmo erro da CLI. Diga "depois de trocar a fonte" antes do comando
- A4 (recomendado) bin/forge-atualizar:438 · (negocio) com o plugin do usuário abaixo da versão nova, o par do incidente (git ref main × github repo) segue parando com rc 1; o aceite 5 virou só a nota. Dúvida ao dono: isso fecha o aceite 5?

## Sondas
- S1 · forge-init --nome Demo --sem-sandbox <proj> com <proj>/.claude/settings.json link pendente para HOME/criado-pelo-init.json · espera: rc!=0 e nada criado fora do projeto · obtido: rc=0, "criado .claude/settings.json" e HOME/criado-pelo-init.json com 706 bytes
- S2 · forge-init --nome Demo --sem-sandbox --forcar <proj> com <proj>/.claude/settings.json link para HOME/alvo.json ({"hooks": {}}) · espera: rc!=0 e HOME/alvo.json byte a byte igual · obtido: rc=0, HOME/alvo.json reescrito com o modelo do projeto
