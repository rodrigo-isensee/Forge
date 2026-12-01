---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p2
commit: 6832664e624870159f694ec48dae93de79d4346b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (erros-p2, P2 de erros-pela-ferramenta, PR 1102, 1ª rodada, E14.1075)

Diff lido: `df18e74d..6832664e` (6 commits): `bin/forge_erros.py` (`ao_anotar`, `armadilhas`, `conserto_sem_vermelho`, `erros_abertos`, `_git`, `_trocar_o_quadro`), `tests/test_forge_erros.py`, a docstring de `tests/evals/test_erros_por_papel.py`, as specs `tests/mutantes/v048-erros-p2*.json` e o contexto novo de M36 e M44 do P1. O `forge-check proximo v048 --etapa E14.1075` recusou a etapa de 4 dígitos (defeito conhecido); segui o brief.

## Verificação
- ci: 6832664e624870159f694ec48dae93de79d4346b verde
- `gh pr checks 1102` no head 6832664e: suíte 1/10 a 10/10, instalação, bateria (passos, verificações longas, python 3.14, pareceres), catraca e catraca (conferência), teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera do parecer.
- `python3 -m unittest tests.test_forge_erros tests.evals.test_erros_por_papel`: 61 testes, OK (3 falhas esperadas, as do eval).
- `bin/forge-mutante --processos 1` nas 6 specs `v048-erros-p2*.json`: 41 de 41 `morreu`.
- `bin/forge-mutante --cobertura --base df18e74d`: nenhuma condição sem mutante; `--conferir --base df18e74d`: os trechos estão no lugar.
- Tamanho (H1): 150 linhas de código em `bin/forge_erros.py`, no teto, sem exceder; um comportamento por função, chamadores fora (P3, P5, P6).

## Escolhas declaradas pelo autor
- **Número do cartão pelo maior já usado mais 1** (o desenho diz consertos + 1): aceito. Com consertos + 1, um cartão fechado sem entrega devolveria o mesmo ID, e o `montar_quadro` junta os movimentos pelo `chave_do_cartao`: os dois cartões virariam um. O maior usado evita a colisão; um ID citado no texto de outro cartão só pula número, sem dano.
- **`;`, `=`, `|` e `·` viram vírgula no título**: aceito. O `ler_marca` do `forge-check` ignora a marca inteira com esses caracteres, e o `; evita:` do título do desenho faria o `kanban --gerar` perder título e pedido. O texto continua da ferramenta.
- **git sem as variáveis `GIT_*` e com `--end-of-options`**: aceito. O `GIT_DIR` de um hook do git desviaria o repositório (o teste prova com `GIT_DIR` falso), e base ou ref que começa com `-` não vira opção (o teste do `--output=x` prova). A remoção de todas as `GIT_*` não tira nada de que o `grep`, o `merge-base` ou o `diff` local precisem.

## Achados
- A1 (bloqueante) bin/forge_erros.py:219 · ID do quadro casado em maiúsculas aqui e por casefold no linha_movida: com `erro-estado-1` no quadro, o novo ERRO-ESTADO-1 reaproveita aquela linha e o `next` da :230 sobe StopIteration, fora do contrato (ID, aviso). Conte os usados sem caixa (re.I) e compare por chave_do_cartao.
- A2 (recomendado) bin/forge_erros.py:29 · LIMIAR_DO_CARTAO repete o LIMIAR_DO_REPETIDO da :18 (a mesma regra, k >= 2): duas constantes podem divergir entre o cartão e a contagem da regra 4. Use uma só.
- A3 (recomendado) bin/forge_erros.py:236 · o historico.md é gravado antes da troca do KANBAN.md; se a troca falha, o aviso diz "quadro intacto", mas o histórico já tem o cartão, e o próximo ao_anotar (que lê só o quadro) abre o n+1. Diga no aviso que o histórico foi gravado, como o cmd_movimento.

## Sondas
- S1 · KANBAN.md com a linha `| erro-estado-1 | x | p0 | forge:tech-lead | 2026-11-01 | 2026-11-01 | — |` em "Fechado sem entrega", 2 erros de estado no p1, `ao_anotar(raiz, "p1", "estado")` · espera: (ID, None) ou (None, aviso) · obtido: StopIteration; quadro e histórico intactos

## Parecer
Reprovado por A1. O resto está correto e bem coberto: o cartão novo entra na 1ª linha de "Pronto para fazer" sob a trava e com troca atômica; o título e as armadilhas não levam texto do pedido, do título nem da Obs.; o `conserto_sem_vermelho` recusa no git que falha, ignora a marca tirada, lê o caminho só no cabeçalho do diff e exige a linha do QA com o merge-base exato. As três escolhas diferentes do desenho estão justificadas. O conserto de A1 cabe nas linhas atuais (troca dentro das :219, :220 e :230), sem passar do teto, e pede um teste com o cartão em minúsculas e o mutante da guarda. A2 e A3 viram cartão depois do merge.
