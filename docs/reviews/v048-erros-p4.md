---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p4
commit: 2bc083606baa7fb01c1253262496b9418d9be324
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (erros-p4, promoção só com a retro dos erros da versão, PR 1100, 1ª rodada, E14.1059)

Diff lido: `df18e74d..2bc08360` (3 commits): `scripts/promover-homolog.py` (`conferir_retro_de_erros` e as duas chamadas), `tests/test_promover_homolog.py` (setUp com a retro e as classes `RetroDosErros` e `RetroDosErrosFalha`), `tests/mutantes/v048-erros-p4.json` (M1 a M4), `tests/test_qa_lote_l08.py:306`, `tests/test_reval_delta.py:146-148` e o fragmento `changelog.d/v048-erros-p4.md`.

## Verificação
- ci: 2bc083606baa7fb01c1253262496b9418d9be324 verde
- `gh pr checks 1100` no head 2bc08360: suíte 1/10 a 10/10, instalação, bateria (passos, verificações longas, python 3.14, pareceres), catraca e catraca (conferência), teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera do parecer.
- `python3 -m unittest test_promover_homolog.RetroDosErros test_promover_homolog.RetroDosErrosFalha test_qa_lote_l08.QaA9Promocao test_reval_delta.Guarda` (da pasta `tests/`): 9 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-erros-p4.json`: M1 (`:197`), M2 (`:196`), M3 (`:211`) e M4 (`:292`) morreram.
- `bin/forge-mutante --cobertura --base df18e74d`: rc 0; `scripts/promover-homolog.py:197` coberta por M1.
- Tamanho (H1): 23 linhas de código em `scripts/promover-homolog.py`; um comportamento.

## Falha fechada
- Retro ausente: `forge_erros.janela` devolve o motivo `erros-<versão>.md: ausente`, a lista não fica vazia e `parar` sai com 1 antes do `gh` (teste `test_sem_retro_a_release_para_antes_do_pr`, sem chamada ao `gh`).
- Erro da janela fora da retro: motivo `fora da retro`, sai com 1 no `--dry-run` e no `--conferir-ref` (M1, M3, M4 provam as três guardas).
- Módulo ausente ou que levanta exceção: o `except Exception` chama `parar` fora do `try`, sai com 1 (M2).
- O portão roda só quando a versão muda (`versao != versao_de(base)`), o mesmo critério do `conferir_contra_main`; sem versão nova não pede a retro (`test_sem_versao_nova_nao_pede_retro`).

## Ajustes de testes de fora do módulo
- `tests/test_qa_lote_l08.py:306`: a asserção passa de "HOME sem `.forge-contrib`" para "HOME sem `.forge-contrib/docs/pedidos`". O que o teste protege é a ausência de pedido de release e de `entrega conferida`, que moram em `docs/pedidos`; a retro criada pela fixture fica em `docs/retrospectivas` e não muda a cobrança da conferência. Não afrouxa.
- `tests/test_reval_delta.py:146-148` (guarda C-2): a entrada nova `("scripts/promover-homolog.py", "docs/retrospectivas/"): (1, "nome")` casa com a única linha da docstring (`:14`); a contagem é exata (`conferir_citacoes` reprova a mais e a menos) e a linha não lê conteúdo (a leitura fica no `bin/forge_erros.py`, já listado). Não afrouxa.

## Achados
- A1 (recomendado) scripts/promover-homolog.py:197 · `if faltas:` trata retorno não-lista (None) do módulo como retro completa: sonda com `falta_na_retro` que devolve None imprime "com todo erro da janela classificado" e segue. Sugestão: exigir `isinstance(faltas, list)` e parar no resto.
- A2 (recomendado) scripts/promover-homolog.py:195 · `except Exception` não pega `SystemExit`: módulo que chama `sys.exit(0)` encerra a promoção com rc 0 sem PR (sonda: rc=0). Sem gatilho hoje (o forge_erros não sai); sugestão: `except BaseException` ou checar `SystemExit` e parar com 1.

## Parecer
Aprovado. O portão falha fechado nos três casos do pedido (retro ausente, retro incompleta, módulo ausente ou que cai), cada guarda tem teste do ramo de falha e mutante que morre, e os dois ajustes de teste de fora do módulo estreitam a asserção ao que ela protege, sem afrouxar. A1 e A2 são contratos do módulo sem gatilho no código atual; viram cartão depois do merge.
