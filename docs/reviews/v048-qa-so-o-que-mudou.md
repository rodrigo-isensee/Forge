---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-qa-so-o-que-mudou
commit: b322e11e3357f49b47e09cb49c4d7693d25e0158
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.962, PR 1087, QA olha só o que mudou)

Escopo: o diff contra a develop (Base-sha 8ed2ca2a), 4 arquivos: `agents/qa-engineer.md`, `changelog.d/v048-qa-so-o-que-mudou.md`, `tests/config.json`, `tests/test_forge_mutante.py`.

- ci: b322e11e3357f49b47e09cb49c4d7693d25e0158 verde

## Achados
- A1 (recomendado) agents/qa-engineer.md:15 · a compactação tirou "Local, rode seus cenários." do passo 4; o "O que mudou" (linha 20) cobre o diff e os testes de regra, não nomeia os cenários do plano do QA; devolver a frase curta ou dizer que eles entram no "testa o diff".

## Parecer
Aprovado. O PR faz o pedido (E14.842): o "O que mudou" no passo 4 manda a 1.ª rodada testar o diff da entrega e os testes de regra que ele alcança, e as voltas seguem pelo `forge-check parecer delta`. O invariante novo vem com `regra: R-QA` e `porque` em `invariantes_motivo`.

Conferência linha a linha da compactação (o que o pedido manda conferir):
- descrição: "de ponta a ponta" virou "E2E", sem perda (o passo 3 já usa E2E).
- passo 1: só reordena os parênteses; os três caminhos continuam.
- passo 4: "você roda" virou "uma vez", e o R-QA, o paralelo e o mesmo head continuam; o "CI pago" perdeu "pronto", que "com o comando local verde" já cobre. Saiu "Local, rode seus cenários." (A1, recomendado: a suíte do CI roda os testes que o QA commita, então não há defeito com gatilho).
- "Revalidação" virou "O que mudou", com o mesmo conteúdo e o escopo da 1.ª rodada a mais.
- passo 5: mesma lista (severidade, passos, esperado e obtido, evidência).
- Nenhum trecho de `invariantes` do arquivo sumiu (`RegrasInviolaveis` verde).

Teste: a âncora `startswith("5. ")` em `tests/test_forge_mutante.py:870` acha uma linha só no arquivo (linha 22) e deixa de depender da redação; se o passo 5 sumir, o `next` falha, o que segue sendo vermelho.

Executado à mão (só o que o diff toca; a suíte inteira no CI acima):
- `python3 -m unittest test_forge_mutante.TextoQueMandaUsarAFerramenta` (em tests/): 3 testes, OK.
- `python3 -m unittest test_forge.RegrasInviolaveis`: OK.
- Mutante do invariante novo: trocar "testa o diff da entrega e roda" por "testa a entrega e roda" em `agents/qa-engineer.md` deixa `test_trechos_obrigatorios` vermelho (morto); arquivo restaurado.
- Sem guarda de código mudada (só texto, configuração e a âncora de um teste): sem mutante declarado a exigir.
