---
name: briefs-e-conferencia
description: Brief selado e entrega conferida pela ferramenta (R-BRIEF, R-PROVA), com o conferente opcional para dúvida de conteúdo. Use ao delegar a um agente, ao receber a entrega e ao montar o brief de volta.
---

# Brief selado e entrega conferida

Texto do Jarvis (L51); a forma é da ferramenta.

## Antes de delegar (`R-BRIEF`)
1. `forge-check brief gerar --pedido <p> --destino forge:<nome> --branch <b> --gravar` monta o brief do pedido e do desenho: base, `Desde:`, etapa e decisões do dono por referência. Nunca parta de outro brief.
2. Preencha só o que é da tarefa (Objetivo, Ler, Entregar, Pronto quando); até 10.000 caracteres, senão o selo reprova. Tarefa em algo protegido (gatilho de `R-SEGURANCA`): antes, a `security-engineer` escreve no brief os ataques que vai testar, até 3 linhas. PQ de teste: forma de `skills/qa-testing/comandos.md` ('Um módulo de teste'). Leia a skill `checagem-do-brief` para o que a ferramenta não sabe (remoto, credencial, efeito fora da worktree). A worktree de outra sessão é só leitura: crie a sua antes (senão o brief oferece `update-branch`). Se não gravável: clone local `git clone -q <repo> ~/.forge-contrib/wt/<nome>-c`, `origin` no GitHub, branch da `origin/develop`.
3. `forge-check brief selar --arquivo <brief> --pedido <p>`: reprovado, corrija o apontado e rode de novo; aprovado, grava o selo e imprime o hash.
4. Delegue com o caminho do brief e o hash. O hook `agentes` recusa brief sem selo ou de hash diferente em agente que escreve (fora conferente e `Explore`). Brief editado pede selo novo. Uma delegação de escrita por branch (Z10); parecer em paralelo.

O `forge:conferente` é opcional: chame-o só com dúvida que a ferramenta não decide, com a mensagem de `forge-check brief mensagem --arquivo <brief> --pedido <p>`.

## Ao receber a entrega (`R-PROVA`)
- `forge-check entrega --pedido <p> --branch <b> --etapa <etapa> --worktree <cópia>`: confere o estado real, roda os PQ que sabe e grava a linha `entrega conferida <sha40>` no `## Histórico`. Nunca escreva essa linha à mão. Opções, D2, PR e rótulo: `conferencia-da-entrega.md` nesta skill.
- Compare-a ao `Provas:` do relatório; divergência volta ao autor.
- Depois, `forge-check classe` e os portões dela em paralelo, no mesmo head (`R-REVIEW`).

## Brief de volta
Os bloqueantes de review, segurança, QA, o recomendado da segurança e o CI vermelho viram **um** brief de volta. Ele vai ao autor da branch, retomado por `SendMessage` até o merge (H2; comando e detalhe em `autor-ate-o-merge.md` nesta skill), revalidação inclusa. Sem `gh run rerun` à toa (`R-CUSTO`).

## Brief que manda escrever parecer
Cite a receita de `envio-de-parecer.md` nesta skill (achado, ID de regra, envio).
