---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-agente-encerra
commit: ddc326518f78c4a6ef16e6547b540499cb7bb0f5
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (AGENTE-ENCERRA-NA-ENTREGA, decisão do dono 1c, PR 1077, 1ª rodada, E14.879)

- ci: ddc326518f78c4a6ef16e6547b540499cb7bb0f5 verde (fora `bateria (espera parecer)`, `bateria (pareceres)`, `bateria` e `catraca`, que esperam o parecer)

## Achados
- A1 (bloqueante) hooks/agentes.py:883 · so_da_branch usa o git da raiz da sessão (repositório principal, sem fetch no sandbox; as cópias são clones). Lá não há a branch nem o commit conferido: conjunto vazio, nenhum agente encerra (S1). O teste (tests/test_agente_encerra.py:61) põe a branch na própria raiz e esconde isso.

## Sondas
- S1 · so_da_branch(forge_check(), Path('/workspaces/Forge'), 'melhoria/v048-agente-encerra', 'develop') · espera: conjunto com ddc32651 (head conferível da branch) · obtido: conjunto vazio (0 commits); na cópia de revisão o mesmo chamado dá 7 commits com ddc32651

## Parecer
Reprovado por A1. O desenho segue a decisão 1c (encerra no disparo, antes do teto; autor com id, sessão e conferida; aviso cala com o histórico perdido), o tamanho cabe no H1 (133 linhas em `hooks/agentes.py`, um comportamento) e as guardas estão cobertas.

A1 · `hooks/agentes.py:863-883` · a prova de que a conferida é da `Branch:` do brief lê refs e objetos da raiz da sessão. No Forge, a sessão do Jarvis roda no repositório principal, e o `forge-copia` documenta que ele não faz fetch no sandbox. O autor trabalha num clone em `~/.forge-contrib/wt/`. Nos projetos, a cópia também é clone (`<projeto>/.forge/wt`, a worktree esbarra no sandbox). Na raiz, `refs/heads/<branch>` e `refs/remotes/origin/<branch>` faltam, ou estão velhas, e o sha conferido não existe (`git cat-file -e` falha para ddc32651, 43950e4d e c41bf48b). O conjunto sai vazio, o agente segue ativo e o requisito da E14.849 (a vaga volta à fila na conferência) não acontece no ambiente real. O teste monta a branch e o commit no mesmo repositório da raiz, um falso mais frouxo que o real (checklist 12). Sugestão: provar a branch sem depender do objeto local. Duas formas possíveis: ler a cópia do autor, que o brief nomeia (`cópia só sua`), com a mesma checagem de caminho de `ler_brief`, ou aceitar a conferida pelo par selo do brief do registro + linha `entrega conferida`, que o Jarvis só grava depois do `forge-check entrega` conferir a branch. Com o conjunto vazio, o comportamento seguro de hoje (o agente fica ativo) se mantém. Também cabe um teste em que a raiz não tem a branch e mesmo assim encerra, ou documentar e testar o limite escolhido. Severidade: bloqueia.

Lido no diff (regras "leitura" do `praticas.md` que o alcançam): nomes e funções curtas, sem duplicação relevante. `R-TETO` está citado no aviso, e a exceção larga tem comentário e mantém o agente ativo. A leitura do pedido não segue link, tem teto de 4 MiB e acontece uma vez por chamada. O ref vem de `REF_SEGURA` sem `..` e sem `-` inicial. Segurança fica no parecer do `security-engineer`.

Ferramentas, rodadas por mim só no diff: `bin/forge-mutante --cobertura --base 7cc653a3` deixa toda condição nova coberta. A única isenta é a `:738(base)`, com motivo, e o M9 da v047 segue matando. Os 28 mutantes de `tests/mutantes/v048-agente-encerra{,-2,-3,-4}.json` e o M14 editado de `v047-h2-autor-fica-2.json` morreram. `tests.test_agente_encerra` e `tests.test_hooks_agentes_autor` dão 36 OK. A suíte inteira fica pelo CI acima.
