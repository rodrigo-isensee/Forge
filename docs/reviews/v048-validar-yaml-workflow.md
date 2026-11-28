---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-validar-yaml-workflow
commit: 418faf58fdeccad239d75eeeaf22b41c9340db1e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 · validador de YAML dos workflows (E13.6, PR #967)

2ª rodada (E13.46), só o delta d7a8c8f9..418faf58 das voltas 1 e 2, base a1971853. A 1ª rodada (E13.17, head d7a8c8f9) reprovou pelo A1 (índice derivado).

## Delta lido
`forge-check parecer delta docs/reviews/v048-validar-yaml-workflow.md`: intervalo d7a8c8f9..418faf58, no domínio `docs/indice-forge.md`, `scripts/validar-yaml-workflow.py`, `tests/mutantes/v048-validar-yaml-workflow.json`, `tests/mutantes/v048-validar-yaml-workflow-b.json`, `tests/test_validar_yaml_workflow.py`. Nada mais foi relido.

## O que o delta resolve
- A1 da 1ª rodada (índice): `docs/indice-forge.md` ganhou a linha de `validar-yaml-workflow.py`; `python3 -m unittest tests.test_indice_forge` OK local, e a parte 4/5 do CI, que caía nele, ficou verde no head.
- Linha sem par (M15, A1 do QA): `test_defeito_depois_de_linha_sem_par_continua_sendo_achado` mata o `continue` trocado por `break`.
- Regex de comentário: `\s#.*$` mais `rstrip()` mantém a semântica (`a: b  # c: d` limpo; `k: v:\t# q` acusado) e é linear. Medi: 40000 espaços em 0,6 ms e 400000 em 4,9 ms; o regex antigo leva 0,21 s com 10000, logo o teto de 0,05 s do teste separa os dois com folga de cerca de 100 vezes.
- `lstat` com `S_ISREG`, teto de 1 MiB lido com `read(TETO + 1)` e lista vazia com rc 2: guardas curtas, mensagem no stderr, sem eco do conteúdo; os 5 workflows do head seguem com rc 0.
- Tamanho (H1): 18 linhas de código no delta; o arquivo todo tem 91. Dentro do teto.

## Verificação local (só o diff)
- `python3 -m unittest tests.test_validar_yaml_workflow tests.test_indice_forge`: 38 testes, OK.
- `bin/forge-mutante --processos 1` nas duas specs: 16 de 16 morreram (M2 e M10 da spec principal e M1 da `-b` por erro do teste, assunto do parecer de QA); `--cobertura --base d7a8c8f9`: as três guardas novas (:66, :72, :77) cobertas por M16, M17 e M18; `--conferir --base d7a8c8f9`: trechos no lugar.
- ci: 418faf58fdeccad239d75eeeaf22b41c9340db1e verde
- suíte: 418faf58fdeccad239d75eeeaf22b41c9340db1e rc=0 módulos=test_validar_yaml_workflow,test_indice_forge
- Checks lidos (run 46170466369: suíte 1/5 a 5/5, baterias passos, verificações longas e python 3.14, instalação e teto de pulados verdes; catraca e conferência verdes no run 46170466413; fora `bateria (pareceres)` e `bateria`, que esperam os pareceres).

## Fora do delta (cartão, não devolve)
- O A4 do parecer de segurança da 2ª rodada (laço dos itens `- ` quadrático, linha 39) está em código anterior ao delta; é do domínio da segurança e não o repito. O A2 da 1ª rodada (`aspas` no fragmento do changelog) segue sem mudança e vira cartão com os recomendados.

## Achados
- A1 (recomendado) tests/test_validar_yaml_workflow.py:107 · o `_rodar` novo repete o A3 da 1ª rodada: subprocesso sem `-I` e com o ambiente herdado; mesma correção, `[sys.executable, "-I", ...]` e `env` mínimo, junto do cartão do A3

## Sondas

## Parecer
Aprovado no delta: o A1 da 1ª rodada está resolvido (índice regenerado, CI do head verde), e a volta 2 entrega o que o delta promete com guardas curtas, mutante por guarda e teste do ramo de falha de cada uma. O único achado é recomendado (higiene do subprocesso do teste, já em cartão pelo A3 anterior). O bloqueio de segurança (A4) é de outro portão e sobre código fora do delta.
