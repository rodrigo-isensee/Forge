---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fila-voltas-revisor-wt-ruido
commit: d0e9eb5060f78584373d73ae5cbba3d1e4de2f12
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v048, VOLTAS-REVISOR-WT-RUIDO (PR 1156, E14.1534)

1.ª rodada, no head d0e9eb50, feita por uma instância diferente da autora. O PR está empilhado sobre o #1153 (melhoria/v048-fila-forge-check, com review próprio e já aprovado). O diff próprio deste item são os commits e72dd8c9 e d0e9eb50 (`git diff e5433f8f d0e9eb50`).

## Escopo lido
- `bin/forge-check:2230-2234` (`cmd_pr`): os shas que o git não lê, devolvidos por `pareceres_conferidos`, perdem as repetições (`dict.fromkeys`, que mantém a ordem) e viram uma linha só, com o 1.º sha e `e mais N`. A linha continua em `saida`, então segue sendo violação na branch de trabalho: nada se afrouxa. Sem sha ilegível, nenhum passo a mais. A outra mensagem (`bin/forge-check:2814`, na volta) já imprimia um sha só e ficou como estava.
- `bin/forge-testes`: `test_voltas_revisor_wt_ruido` entra no mapa `FORGE_CHECK`.
- `tests/test_voltas_revisor_wt_ruido.py`: cobre vários shas com um repetido (uma linha, `e mais 2`) e um sha só (o texto de antes, sem contagem). Usa a fixture `ComParecer` e `guarda_git`, que já existiam.
- `tests/mutantes/v048-fila-voltas-revisor-wt-ruido.json`: um mutante por guarda (VR-M1 a VR-M3).
- `changelog.d/v048-fila-voltas-revisor-wt-ruido.md`.
- Tamanho (H1): 6 linhas de código em `bin/forge-check` e 1 em `bin/forge-testes`, um comportamento só.

## Verificação
- ci: d0e9eb5060f78584373d73ae5cbba3d1e4de2f12 verde
- run 47196315367 (headSha d0e9eb50, conclusion success): as 10 partes da suíte, instalação, passos, verificações longas, python 3.14, teto de pulados e árvore provada; `bateria (espera parecer)` está pendente porque espera este parecer
- teste novo: `python3 -m unittest -v tests.test_voltas_revisor_wt_ruido` · 2 testes, OK
- mutantes da spec, com a carga em 2,07: `bin/forge-mutante --processos 1 tests/mutantes/v048-fila-voltas-revisor-wt-ruido.json` · VR-M1 morreu (2230), VR-M2 morreu (2232), VR-M3 morreu (2231)
- cobertura das guardas: `bin/forge-mutante --cobertura --base e5433f8f` · 2230 e 2232 cobertas (VR-M1, VR-M2)

## Achados
- A1 (recomendado) tests/test_voltas_revisor_wt_ruido.py:25 · o assertNotEqual(rc, 0) não prova que a linha agrupada segue violação: a fixture não tem parecer nenhum, e o rc já sai diferente de 0 pelos pareceres ausentes. Dar à fixture os pareceres aprovados da branch, para que só a linha ilegível reprove

## Parecer
Aprovado. A mudança faz o que o cartão pede, nem mais nem menos. A parte PARECER-SUMIDO-REPROVA ficou de fora do PR, que diz o motivo: ela afrouxaria a checagem. O código é legível, e as três guardas têm mutante morto e teste de comportamento. O CI do head está verde. O A1 é recomendado: o rc não é o que a mudança decide, e o VR-M1 já é morto pela igualdade das linhas. Depois do merge, ele vira cartão nas ideias.
