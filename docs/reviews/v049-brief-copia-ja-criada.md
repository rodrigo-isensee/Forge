---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-copia-ja-criada
commit: 17142de1ceafecdcf2ff3d296a829a9853a66366
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049 (BRIEF-COPIA-JA-CRIADA, PR 1272, E1.673; revalidações E1.697 e E1.712)

## Revalidação (volta 2, E1.712, head 17142de1)
Veredito sobre `17142de1ceafecdcf2ff3d296a829a9853a66366`: **APROVADO**. O A3 da segurança fica com ela; no código, nada bloqueia. Um recomendado (A3 abaixo), sobre o efeito no Forge.

- ci: 17142de1ceafecdcf2ff3d296a829a9853a66366 verde
- checks lidos (run 47603274968): suíte 10/10, bateria passos, pareceres, verificações longas e python 3.14, instalação, teto de pulados, árvore já provada, todos `pass`; catraca (conferência) `pass` no run 47603274919; ficam de fora `bateria` e `catraca`, que esperam o parecer e o rótulo, pela G3
- delta lido: `forge-check parecer delta docs/reviews/v049-brief-copia-ja-criada.md`, intervalo `0e6da613..17142de1` (o código muda só em `bcde4d64..17142de1`; o resto são pareceres); no domínio só `bin/forge-check`, `tests/test_forge_copia.py`, `tests/mutantes/v049-brief-copia-ja-criada.json` e `-2.json`. Já lido, sem mudança: o restante, nas rodadas anteriores.
- `repositorio_proprio` (`bin/forge-check:11187`): o git-common-dir tem de ser o `.git` da própria cópia (clone) ou o do repositório do pedido, e a cópia tem de ser o topo de uma worktree registrada nele. Fecha o gitfile para o `.git` de outro clone (S3), a worktree do clone de outro agente (S4) e o gitfile para a worktree de outro agente no pedido (não registrada). A chamada em `copia_ja_criada` (`:11207`) fica depois das guardas do caminho e do origin, antes da branch e da limpeza; ordem certa.
- Guarda do topo removida (o mutante do topo saiu da spec): equivalente. Pasta comum dentro de um clone tem o common-dir do clone, nem o `.git` dela nem o do pedido; dentro do repositório do pedido, passa pelo common-dir mas não é worktree registrada. `test_pasta_comum_dentro_de_repositorio_na_branch_nao_conta` segue e entrou nos testes do mutante da chamada (`:11207`). O `do_pedido` sem rc só é lido depois de `origin_normal(raiz)` ter respondido, então o git no `raiz` funciona.
- Testes novos: `test_gitfile_para_o_git_de_outro_agente_nao_conta`, `test_worktree_do_clone_de_outro_agente_nao_conta` e `test_gitfile_para_a_worktree_de_outro_agente_no_pedido_nao_conta` testam o comportamento (o nome sai com `-2`) e o dono segue valendo; nenhum lê a fonte. O `worktree()` do preparo passou ao repositório do pedido, o que o novo contrato exige.
- Mutantes novos no `-2.json`, para o common-dir (`:11192`), a worktree registrada (`:11196`) e a chamada (`:11207`): um por guarda mudada, cada um com teste do ramo de falha.
- testes afetados, à mão (`FORGE_SUITE_PROCS=1`): `python3 -m unittest tests.test_forge_copia.BriefCitaACopiaJaCriada tests.test_forge_copia.BriefSugereACopia`: 27 testes, OK
- mutantes: `bin/forge-mutante tests/mutantes/v049-brief-copia-ja-criada-2.json`: os 7 morreram; `v049-brief-copia-ja-criada.json`: os 7 morreram.
- Efeito no uso real (pergunta do brief), sonda com `copia_ja_criada` importado do head sobre as cópias reais em `~/.forge-contrib/wt`: o clone `forge-copia clone` (o que o brief manda no projeto e na revisão) conta com qualquer `raiz`; a worktree do clone `wt/base` conta só com `raiz` = `wt/base` e não conta com `raiz` = `/workspaces/Forge`. Falha fechada: o brief manda criar a `-N`, como antes do PR. No projeto e no revisor, o cartão vale; no autor do Forge, depende de onde o brief é gerado. Não bloqueia: sem risco e sem regressão sobre a develop (que nunca reusava); é o A3.
- tamanho (H1): o delta soma cerca de 13 linhas de código; o item fica perto de 65, dentro do teto.

## Achados
- A3 (recomendado) bin/forge-check:11192 · Worktree do clone wt/base não conta com o brief gerado da raiz /workspaces/Forge (sonda acima): no Forge, o autor quase nunca recebe "já criada". Corte: aceitar também o common-dir de um clone do mesmo origin na pasta das cópias que não é cópia de papel, ou gerar o brief com --raiz wt/base.

## Revalidação (volta 1, E1.697, head 0e6da613)
Veredito sobre `0e6da61307e2b41b9ebed6c9b16dc64fda11d62a`: **APROVADO**. A1 e A2 fechados; nenhum achado novo.

- ci: 0e6da61307e2b41b9ebed6c9b16dc64fda11d62a verde
- checks lidos (run 47597756919): suíte 10/10, bateria passos, pareceres, verificações longas e python 3.14, instalação, teto de pulados, árvore já provada, todos `pass`; catraca (conferência) `pass` no run 47597804224; ficam de fora `bateria` e `catraca`, que esperam o parecer e o rótulo, pela G3
- delta lido: `forge-check parecer delta docs/reviews/v049-brief-copia-ja-criada.md`, intervalo `80fb5492..0e6da613`; no domínio só `bin/forge-check`, `tests/test_forge_copia.py`, `tests/mutantes/v049-brief-copia-ja-criada.json` e `-2.json`. Já lido, sem mudança: o restante, na rodada 1. Os pareceres de QA e segurança do delta não são código.
- A1 fechado: `copia_ja_criada` (`bin/forge-check:11190`) recusa `os.path.islink(caminho)` antes do `rev-parse`, e o S1 virou `test_link_no_nome_do_papel_nao_conta` (`tests/test_forge_copia.py:1133`), com a sonda no docstring; o S1 da segurança (link para a cópia de outro agente) é o `:1144`, e a cópia de verdade segue valendo para o dono.
- A2 da segurança, nas mesmas linhas: `origin_normal` (`bin/forge-check:11179`) normaliza como o `url_normal` do forge-copia (barra final, depois `.git`) e devolve None sem origin; a guarda (`:11193`) recusa sem origin no repositório do pedido (falha fechada) e com origin diferente. `test_clone_do_mesmo_origin_conta` (`:1167`) prova que o clone do mesmo origin, em outra grafia, ainda conta. O `raiz` que chega a `copia_sugerida` é o do repositório (o mesmo do `e_o_forge`), não a raiz dos pedidos.
- A2 deste parecer fechado: `BriefComum` (`tests/test_forge_copia.py:942`) junta só o preparo, sem `test_*`; as duas classes herdam dele e do `TestCase`, e a filha deixou de rodar de novo os testes da mãe (32 para 24 na rodada à mão abaixo, sem teste perdido).
- O teste da pasta comum (`:1118`) ganhou o mesmo origin, para o M1 morrer só pelo topo e não pela guarda nova; correto.
- testes afetados, à mão: `python3 -m unittest tests.test_forge_copia.BriefCitaACopiaJaCriada tests.test_forge_copia.BriefSugereACopia`: 24 testes, OK
- mutantes: `bin/forge-mutante tests/mutantes/v049-brief-copia-ja-criada-2.json`: M9 (link), M10 (outro origin), M11 (sem origin no pedido), M12 (origin vazio vira None) morreram; `v049-brief-copia-ja-criada.json`, com M6 e M7 no texto novo: M1 a M8 morreram. Um mutante por guarda mudada, cada um com teste de comportamento do ramo de falha.
- tamanho (H1): o delta soma cerca de 15 linhas de código; o item fica perto de 52, dentro do teto.
- segurança: a revalidação dela (E1.699, commit 54204475) reprova pelo A3 (gitfile ou worktree do clone de outro agente passa como já criada, `bin/forge-check:11195`); o domínio é dela e não refaço aqui. A correção muda o head e pede nova revalidação deste parecer pelo delta.

## Rodada 1 (head 80fb5492, reprovado)

- ci: 80fb549287c952b77987224298b4dbc7acdca2cf verde (run 47594085221 do CI: suíte 10/10, bateria passos, pareceres, verificações longas e python 3.14, instalação, teto de pulados, todos `success`; a catraca fica de fora pela G3)
- testes afetados, rodados à mão: `python3 -m unittest tests.test_forge_copia.BriefCitaACopiaJaCriada tests.test_forge_copia.BriefSugereACopia`: 32 testes, OK
- mutantes: `bin/forge-mutante tests/mutantes/v049-brief-copia-ja-criada.json`: M1 a M8 morreram; `v0478-clone-nome-unico.json`: M1 a M8 morreram (M4 e M7 por erro do teste declarado, não por asserção, como já era antes do PR); `v0481-docs-ok.json`: M1 a M5 morreram
- tamanho (H1): cerca de 37 linhas de código em `bin/forge-check`, um comportamento só; dentro do teto

## Achados da rodada 1
- A1, bloqueante, fechado em a28956a2 (ver a revalidação). Link no nome do papel passa como cópia já criada: o `realpath` dos dois lados segue o link, e o brief manda trabalhar na cópia apontada (de outro agente ou de fora da pasta). Desfaz a regra do `ocupado` do forge-copia (link nunca livre). É o A1 da segurança; S1 confirma.
- A2, recomendado, fechado em a28956a2. `BriefCitaACopiaJaCriada` herda de `BriefSugereACopia` e roda de novo os testes da mãe com o setUp extra (repositório e worktrees). Sugestão: herdar só a base dos auxiliares (`gerar`, `tmp`, `home`), sem os `test_*`.

## Sondas
- S1 · worktree limpa em melhoria/x fora de wt, `ln -s` dela para wt/x-dev-exemplo; `forge-check brief gerar` de código para dev-exemplo · espera: `(novo)` com wt/x-dev-exemplo-2 (link nunca é a cópia do papel) · obtido: `cópia só sua (já criada)` com wt/x-dev-exemplo, o link

## Desenho
- `copia_ja_criada(caminho, branch)`: as três guardas (topo próprio, branch atual, `status --porcelain` vazio) são as certas para "cópia deste papel, pronta". Falta recusar o link antes do `rev-parse` (A1): `os.path.islink(caminho)` devolve `False`, e o topo se compara com `os.path.abspath(caminho)`. O A2 da segurança (origin diferente do repositório do pedido) é dela e já está no parecer de segurança; a correção vale nas mesmas linhas.
- `copia_sugerida(..., reusar)`: a sequência dos candidatos sai do próprio `nome_unico` (o primeiro nome num diretório vazio, depois `-2`, `-3`), então não duplica a fórmula do nome, e o laço para na livre, que o `nome_unico` garante existir; termina sempre. O revisor não reusa (`reusar = etapa not in ETAPAS_DE_PARECER`, COPIA-REVISAO), coberto pelo M8.
- `montar_brief`: a nova linha "(já criada)" vem antes do ramo de parecer; no parecer a `copia` é a livre, que não é cópia git, e o ramo de revisão segue igual.

## Cobertura dos mutantes
Um mutante por guarda mudada, cada um com teste de comportamento do ramo de falha: M1 topo (pasta comum dentro de repositório), M2 branch (outra branch), M3 limpeza (arquivo novo), M4 `reusar` (já criada sai), M5 o laço (a de sufixo -2), M6 a guarda no laço (outra branch antes), M7 a linha do brief, M8 o parecer não reusa. Nenhum teste lê a fonte. Com a correção do A1, a guarda do link pede o M9 e o teste com o link.

## Specs antigas alinhadas
Só o texto do `de` e do `para` mudou, sem trocar o teste nem o alvo da guarda:
- `v0478-clone-nome-unico.json` M7: `copia_sugerida(raiz, branch, papel_destino) if branch else None` passou a `copia_sugerida(raiz, branch, papel_destino, reusar) if branch else None` (e o `para` com `if True`).
- `v0481-docs-ok.json` M3 e M5: `if copia and valor_de_shell_seguro("raiz", copia) and etapa in ETAPAS_DE_PARECER:` passou a `elif ...` (o `para` de M3 com `and False`, o de M5 sem o `valor_de_shell_seguro`).
As guardas continuam com o mesmo sentido, e os mutantes morrem no head.

## Práticas e commits
Três commits na ordem certa (ataque vermelho na develop, correção, alinhamento das specs), Conventional Commits em português e fragmento em `changelog.d/`. Docstrings citam o cartão. Nada de regra afrouxada.

## Parecer
Reprovado pelo A1: defeito provado (S1) que desfaz uma guarda já revisada do CLONE-NOME-UNICO. Correção pequena em `copia_ja_criada` (recusar link e comparar sem seguir link), com teste do link e mutante declarado; o A2 da segurança entra na mesma volta. O A2 deste parecer é recomendado e vira cartão depois do merge.
