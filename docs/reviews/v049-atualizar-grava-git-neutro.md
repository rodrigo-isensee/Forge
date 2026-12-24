---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-grava-git-neutro
commit: 7973c21f7ab5dbb733df2e8e2a25b70412b47e58
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, a volta de versão com submódulo em outro commit (PR 1738, E1.3949)

Delta lido: de 82bd37045d4469d3674f55b0235479c8157907a7 a 7973c21f7ab5dbb733df2e8e2a25b70412b47e58. O resto do PR foi lido nas rodadas anteriores.

- ci: 7973c21f7ab5dbb733df2e8e2a25b70412b47e58 verde

## Parecer
Aprovado, sem achado novo.

afrouxamento real: não. O delta só acrescenta uma recusa: a volta que não consegue registrar os arquivos sai com erro. Nenhum teste, limiar ou mutante saiu.

## Estado dos achados anteriores
- **A4: fechado.** O teste do filtro roda a volta sem a trava opcional do git e confere que o arquivo filtrado chega à guarda de `bin/forge_versoes.py`. O job de mutação de `tests/mutantes/v049-atualizar-grava-git-neutro-2.json` passou neste head.
- **A5: fechado.** `bin/forge-voltar-versao:73` guarda o código do `git add`; se falha, avisa, sai com 1 e não marca o ponto de retorno como usado. O teste cobre a trava só no `add` e do `add` em diante. O mutante dessa guarda está na spec `-3.json`, com o job verde.
- **A2, A3 e A6: cortados** por decisão técnica (E1.3948). Eram recomendados e não bloqueiam.

## Limite da guarda nova: projeto que ignora a pasta `.forge` inteira
Não bloqueia: é caso montado, não regressão do uso real.
- O `forge-init` ignora só itens de dentro da pasta (`.forge/run/`, `.forge/deps/`, `.forge/wt/`, `.forge/perfil`, `.forge/novo-projeto.json`, `.forge/onboarding.md` e `.forge/ordens/`), no `.gitignore` ou, com `--sem-versionar`, no `.git/info/exclude`. O modelo de projeto não traz `.gitignore`. Nos dois modos o `git add` da volta sai 0, e com as regras do `.gitignore` a volta inteira conclui e registra.
- Com `/.forge` ou `.forge/` ignorada e o arquivo versionado à força, o `git add` sai 1 e, mesmo assim, põe a mudança no índice. Para chegar à volta assim, a regra precisa entrar depois da atualização já mesclada: com ela antes, o `forge-upgrade` já para, e o `git add` dele que confere o código é o mesmo da base.
- Nesse caso a volta avisa, sai com 1 e deixa os arquivos restaurados na branch nova e no índice; o ponto de retorno continua disponível e nada se perde. Basta a pessoa fazer o commit.

## Perguntas do brief
- **O texto dos comandos diz que os submódulos ficam como estão?** Em parte, como na rodada anterior: o `forge-upgrade` avisa no fim; o `forge voltar-versao` não diz (A6, cortado). O corpo do PR e o fragmento do changelog dizem.
- **Há afrouxamento real?** Não, pelo motivo acima.

## O que foi conferido
- CI lido com `gh pr checks 1738`: suíte verde nas 10 partes, os 9 jobs de mutação das specs do diff verdes, instalação e catraca verdes. Pendente só o job que espera o parecer.
- Teste do diff rodado aqui: `tests.test_atualizar_grava_git_neutro`, 24 testes, verdes, no git 2.53.0. Os mutantes não rodaram aqui: vale o CI.
- Sondas em repositório de brinquedo: cinco regras de ignorar com o `git add` da volta, e a volta inteira com as regras do `forge-init` e com `/.forge` posta depois do merge.
- Tamanho: 134 linhas em `bin/`, como o PR declara, dentro do teto.
- Segurança: parecer próprio do `security-engineer`.
