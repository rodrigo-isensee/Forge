---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-git-neutro
commit: 33bed99efc33cc7bc766b54311e1cb3b744428ec
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1724, uma leitura só confere mudanças não salvas)

1.ª rodada no head 33bed99e (E1.3852), diff inteiro `66bf0d27..33bed99e`. O código entregue se comportou como descrito em todas as sondas; a reprovação é pela prova: duas guardas não têm teste que as segure, e a mutação do CI está vermelha por isso.

**afrouxamento real: não.** As conferências que paravam seguem parando, a restauração que dava falha por "nada mudou" agora avisa, e as três isenções de mutante são de guardas que mudaram de arquivo e têm mutante no lugar novo, morto no CI.

Gatilhos: execução de processo sobre configuração do projeto, especificação de mutante.

## O que foi conferido
- **Leitura no caminho protegido: sim.** `forge atualizar` (`bin/forge-atualizar:64`), as três conferências do `forge-upgrade` (`bin/forge-upgrade:36`) e as fotos da restauração (`bin/forge_versoes.py`, `arquivos_alterados`) passam por `estado`; não sobrou `git status` direto nesses arquivos.
- **Leitura que falha: para ou avisa.** Índice ilegível: os dois comandos param (o `forge-upgrade` com código 2) e a restauração não toca em nada e avisa.
- **As três isenções da spec `-5`: motivo verdadeiro.** O nome de origem do renomeado, o código de saída do git e a entrada vazia estão em `estado` e `_git_neutro`; os três mutantes citados de `v049-atualizar-porcelain.json` apontam para essas linhas, e o job dessa spec está verde.
- **Texto público:** fiel ao código, salvo o "do mesmo jeito" do changelog (A3).

## Achados
- A1 (bloqueante) tests/test_atualizar_git_neutro.py:159 · o caso da config da worktree não prova a guarda de bin/forge_versoes.py:516: os mesmos nomes de filtro já estão na config local desde a 1.ª volta do laço. O mutante sobrevive no CI (S1). Correção: config limpa ou nome próprio a cada volta.
- A2 (bloqueante) tests/test_atualizar_git_neutro.py:160 · o nome fora do UTF-8 só é testado em filtro, que é achado com ou sem o LC_ALL=C de bin/forge_versoes.py:511; a guarda só muda o resultado no nome de gancho. O mutante sobrevive no CI (S2). Correção: testar o evento de gancho com esse nome.
- A3 (recomendado) bin/forge-upgrade:36 · sem o -unormal que o forge-atualizar passa: com status.showUntrackedFiles=no, a cópia com arquivo novo passa por limpa e ele entra no commit do upgrade (reproduzido). Já era assim; contraria o "do mesmo jeito" do changelog. Correção: passar -unormal.

## Sondas
- S1 · bin/forge_versoes.py:516 sem o escopo da worktree, filtro só nessa config · espera: o teste declarado falha · obtido: a guarda faz diferença na sonda isolada, mas o teste passa sem ela; mutante sobrevivente no CI
- S2 · leitura da config com LC_ALL=C e com C.UTF-8, filtro e gancho de nome fora do UTF-8 · espera: o teste declarado distingue os dois · obtido: o filtro sai nos dois, o gancho só com C; mutante sobrevivente no CI

## Detalhe dos achados
- **A1 e A2:** severidade média, esforço P, dono: autor do PR. O código entregue está certo nos dois pontos; sem a prova, uma mudança futura tira a proteção com a suíte verde. Não se resolve com isenção: as duas guardas têm efeito demonstrado.
- **A3:** severidade baixa, esforço P, dono: autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito.
- ci: run 51584252768 no head 33bed99e: `mutação (specs do diff)` em `fail` para `v049-atualizar-git-neutro.json` e `v049-atualizar-git-neutro-2.json`, um sobrevivente em cada; as outras quatro specs em `pass`. Partes da suíte 3.12 ainda pendentes na emissão; não mudam o veredito.
- Rodados aqui: `tests.test_atualizar_git_neutro` e `tests.test_atualizar_tropecos.NaoSalvas` (27 testes, OK), na versão 2.53.0 do git.
- Ferramentas: leitura do diff e sondas locais em repositório descartável; nenhuma varredura externa.
