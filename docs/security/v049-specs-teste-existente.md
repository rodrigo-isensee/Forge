---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-specs-teste-existente
commit: d426e182f4d5a529b61855f0aeaf857c779006e0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1709, specs de mutante com teste que existe, E1.3752)

- ci: d426e182f4d5a529b61855f0aeaf857c779006e0 verde

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-testes`, e as specs de mutante que provam o hook `parecer`, o `forge-check pr` e o modelo do sandbox).

## Conclusão
Aprovado, sem achado. Afrouxamento real: não.

**Algum controle fica menos provado com a troca dos testes citados?** Não; os cinco mutantes citavam teste inexistente e agora são mortos.
- Nenhum mutante sumiu nem mudou de guarda, arquivo ou troca: o diff das duas specs só toca a lista `testes`.
- Base entregue ao `cmd_pr` (`hooks/parecer.py:937`): teste novo pelo `git merge`, que não lê o resultado gravado. O 0 esperado tem contraste no mesmo caminho: a mudança do autor é recusada com 2 e cita `src/app.js` (`tests/test_k164_mesma_base.py:40`).
- Base fora do fluxo (`bin/forge-check:1645`): teste novo que exige o motivo da recusa (`src/outro.js`), e não só o ID da regra (`tests/test_k164_mesma_base.py:48`).
- Base resolvida pelo hook (`hooks/parecer.py:915`) e base devolvida pela `base_do_delta` (`bin/forge-check:1654`): passam a citar testes que já existiam.
- Caminhos negados no modelo de projeto (`templates/projeto/.claude/settings.json:41`): é o nome atual do teste, que confere a lista e a ausência da fila (`tests/test_sandbox_controle.py:73`).
- Os fixtures do K-164 continuam na suíte; nenhum teste, fixture, hook ou regra foi removido ou alterado.

**A linha em `bin/forge-testes` enfraquece algum controle?** Não. Ela só acrescenta o módulo novo ao mapa `FORGE_CHECK` (`bin/forge-testes:190`). Comparei base e head para `bin/forge-check`, `hooks/parecer.py`, `bin/forge_run.py` e os dois primeiros juntos: o mapa só ganha o módulo novo, não perde nenhum, e o plano local cortado pelo limite fica igual. O escopo fica com o review.

## Provas executadas
- CI deste commit (run 51538386261): suíte verde nas 10 partes. Na mutação, morreram os 4 mutantes da `k164-mesma-base` e os 13 da `v0479-sandbox-controle`, entre eles os cinco alterados.
- Na minha cópia, os cinco testes citados passam sem mutante.

## Achados

## Sondas

## Detalhe dos achados
Sem achado de segurança. Observação de texto, ao `tech-lead`: na spec `k164-mesma-base`, a guarda da base resolvida pelo hook fala em merge puro, mas o teste citado não faz merge; ele cai por outro efeito da mesma troca. O autor já declara isso no PR. Pela leitura, o teste novo do `git merge` também cobre essa guarda, porque a troca entrega ao `cmd_pr` a mesma base vazia.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, os testes citados, a comparação do mapa e os logs do CI. A mutação não foi repetida localmente: o CI a rodou neste commit.
