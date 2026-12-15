---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-sem-mapa
commit: d0b9028266d68c366b5aa4359f5936cccba280e5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1496, FORGE-TESTES-SEM-MAPA, revalidação E1.2262)

Gatilhos: arquivo sensível da catraca (bin/forge-testes), controle que decide quais testes rodam (consumido pelo forge-mutante da CI)

## Resumo
Volta por delta sobre o parecer anterior (commit 7b498d22); a rodada anterior fica no git. Delta lido pelo `forge-check parecer delta` (7b498d22..d0b90282): no domínio, só `bin/forge-testes` (comentário do mapa, docstring de `planejar` e a guarda em `bin/forge-testes:422`). Fora do domínio, li também os testes novos em `tests/test_testes_tocados.py`, as duas specs em `tests/mutantes/` e o fragmento do changelog.

Achados anteriores:
- A3 (bloqueante): **fechado**. A guarda passou a `not (raiz / caminho).is_file()` (`bin/forge-testes:422`; a linha 421 é o comentário). Tudo o que não é arquivo no disco vai à suíte completa e nunca entra em `sem_mapa`. A sonda S4 volta à completa, e as variações também (sondas S5 a S9 abaixo). O arquivo existente sem mapa segue a decisão do dono (aviso e rc 0). O corpus legítimo não mudou: `skills/qa-testing` e `bin/forge-sugerir` seguem no plano dirigido. Sem `--listar`, a pasta apagada e a inexistente dão rc 2, sem "nada a rodar". Isso está provado pelo teste novo da classe Execucao numa cópia temporária; a sonda sem `--listar` não foi rodada aqui, por ordem do brief.
- O reforço da guarda do módulo de teste apagado (`bin/forge-testes:417`, spec `tests/mutantes/v049-testes-sem-mapa.json`) é necessário. Com a guarda nova, o módulo apagado vai à completa de qualquer jeito. Por isso, os dois testes antigos da spec já não matam a troca que tira `SUBMODULO_DE_TESTE`. Só o teste novo mata essa troca, com o módulo presente no disco e fora do discover (conferido à mão: 1 falha, a do teste novo).
- A troca de `not is_file()` por `is_dir()` na guarda da linha 422, nova na spec `tests/mutantes/v049-testes-sem-mapa-2.json`, é morta pelos dois testes novos. Conferido à mão: 8 falhas com ela e 8 com a guarda desligada (`False`). A mutação das duas specs do diff está verde na CI.
- A2 (recomendado, não explorável): **aberto**, sem mudança (`bin/forge-mutante` está fora do delta). Segue como cartão próprio do tech-lead.

CI do head d0b90282: todos os checks verdes, mutação das duas specs do diff inclusa. Só `bateria (espera parecer)` está pendente.

## Achados
- A2 (recomendado) bin/forge-mutante:1835 · não explorável: aberto, sem mudança; o equivalente e o par sozinho perdem testes no limitar. Cartão próprio do tech-lead

## Sondas
- S4 · com tests/evals removida da árvore: bin/forge-testes --listar -- tests/evals · espera: suíte completa · obtido: "suíte completa (tests/evals sem mapa)", rc 0
- S5 · tests/evals removida: --listar -- tests/evals/, ./tests/evals e tests/evals/test_erros_por_papel.py · espera: suíte completa · obtido: suíte completa nos três, rc 0
- S6 · --listar -- naoexiste, naoexiste/, tests/naoexiste e bin/sub-inexistente · espera: suíte completa · obtido: suíte completa nos quatro, rc 0
- S7 · link simbólico quebrado na raiz (link-quebrado para alvo-inexistente) e link para bin: --listar -- link-quebrado / link-pasta · espera: suíte completa · obtido: suíte completa nos dois, rc 0
- S8 · tests/evals removida, misturada com arquivo sem mapa: --listar -- LICENSE tests/evals, nas duas ordens · espera: suíte completa · obtido: "suíte completa (tests/evals sem mapa)", rc 0
- S9 · corpus legítimo: --listar -- LICENSE e link para LICENSE · espera: aviso "sem teste no mapa" e "nada a rodar", rc 0 (decisão do dono) · obtido: igual

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática, com sondas locais de `--listar` no head d0b90282: a árvore foi alterada só no disco e restaurada depois, e `git status` ficou limpo. Rodei também os cinco testes das guardas A1 e A3 e o novo do módulo fora do discover, com 5 OK, e as três trocas das guardas aplicadas à mão. Faltam no ambiente: o varredor de segredos, o SAST e os linters de workflow. A lacuna não pesa aqui, porque o delta não toca workflow nem segredo.
