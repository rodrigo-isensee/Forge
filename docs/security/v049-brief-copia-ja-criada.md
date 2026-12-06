---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-copia-ja-criada
commit: 80fb549287c952b77987224298b4dbc7acdca2cf
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (BRIEF-COPIA-JA-CRIADA, PR 1272, E1.675)

Gatilhos: controle do Forge (`bin/forge-check`, `copia_ja_criada` e `copia_sugerida` com reuso, a cópia que o brief manda o agente usar).

- ci: 80fb549287c952b77987224298b4dbc7acdca2cf verde (suíte 10/10, bateria, instalação, teto de pulados, catraca conferência); pendentes só "bateria (espera parecer)" e "catraca (espera rótulo)", que dependem deste parecer e do rótulo do dono.
- rodado aqui: as sondas S1 a S3 abaixo, importando `bin/forge-check` do head revisado num HOME temporário (worktree, clone e link locais, sem rede).

## Leitura
- Diff b190a739..80fb5492: `bin/forge-check` (+39/-4), testes em `tests/test_forge_copia.py` (6 casos novos), specs de mutante e o fragmento do changelog.
- O brief agora cita como "já criada" a primeira tomada da sequência `<branch>-<papel>`, `-2`... que seja topo de cópia git, na branch e limpa (`bin/forge-check:11179-11189`, `:11210-11221`, `:11307-11311`). Etapa de parecer não reusa (`reusar=False`): a sonda confirma que o revisor segue no clone novo.
- Outra branch: recusada (`atual != branch`, S3). Outro papel: o nome inclui o papel; colisão só com papel que seja outro papel mais `-<n>`, que não existe no time; sem achado.
- `git status` na pasta candidata roda com `core.fsmonitor=false` e hooks em `/dev/null` (`GIT_NEUTRO`, `bin/forge-check:608`): pasta plantada não executa código no Jarvis.

## Achados
- A1 (bloqueante) bin/forge-check:11183 · Link aceito como cópia já criada: `realpath` dos dois lados segue o link, então `<branch>-<papel>` apontando para a cópia de outro agente passa e o brief manda trabalhar nela; desfaz o A1 de segurança do `ocupado` do forge-copia (S1).
- A2 (bloqueante) bin/forge-check:11179 · Cópia de outro repositório aceita: `copia_ja_criada` não compara o origin com o do repositório do pedido; um clone de outro remoto, na mesma branch e limpo, sai como "já criada" e o agente envia o trabalho a esse remoto (S2).

## Sondas
- S1 · `ln -s wt/x-developer wt/x-qa-engineer` (x-developer worktree limpa em melhoria/x); `copia_sugerida(raiz, "melhoria/x", "qa-engineer", True)` · espera: wt/x-qa-engineer-2 (link nunca é a cópia do papel) · obtido: wt/x-qa-engineer (o link, que aponta para a cópia do developer)
- S2 · `git clone -b melhoria/x <outro-repo> wt/x-devops-engineer`; `copia_sugerida(raiz, "melhoria/x", "devops-engineer", True)` · espera: wt/x-devops-engineer-2 (outro origin não conta) · obtido: wt/x-devops-engineer

## Detalhe dos achados
**A1.** Evidência: `bin/forge-check:11183` compara `os.path.realpath(topo)` com `os.path.realpath(caminho)`; com o link, os dois resolvem para o alvo. O `nome_unico` trata link como ocupado (`bin/forge-copia:102`), então o laço de `:11216-11220` passa justamente pelo link e o aceita. Caminho de ataque: qualquer agente local com escrita em `~/.forge-contrib/wt` (por erro ou por injeção de prompt) cria o link; o Jarvis gera o brief seguinte do papel e ele diz "cópia só sua (já criada) ... trabalhe nela"; o agente escreve e commita na cópia de outro, misturando trabalho e contornando CLONE-NOME-UNICO. Antes do PR, o mesmo cenário dava o `-2` novo. Severidade: média (integridade local, regressão de controle já revisado). Correção mínima: em `copia_ja_criada`, recusar `os.path.islink(caminho)` (e comparar `os.path.abspath`, não o `realpath`, com o topo), mais um teste com o link. Esforço: P. Dono: developer (autor do PR).

**A2.** Evidência: `bin/forge-check:11179-11189` só confere topo, branch e limpeza. Caminho de ataque: clone de outro remoto (um fork, um repositório de teste) deixado ou plantado no nome do papel, na branch do pedido; o brief o cita como a cópia do agente, e o `git push origin <branch>` do agente vai a esse remoto, com o trabalho do pedido. Severidade: média. Correção mínima: exigir que `git remote get-url origin` da candidata, pelo `url_normal` do forge-copia (`bin/forge-copia:334`), seja igual ao da raiz (na worktree o origin é o do repositório comum, e passa); sem origin ou diferente, não conta. Teste com clone de outro origin. Esforço: P. Dono: developer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e sondas em Python da biblioteca padrão; nenhuma varredura externa (o diff não toca dependência, workflow nem segredo).
