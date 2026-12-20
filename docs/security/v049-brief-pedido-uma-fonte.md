---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-pedido-uma-fonte
commit: ce2e22fd76bd78a3134cf3e6a88cde873bed5e6e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (PR 1614, E1.3048)

Escopo: o mesmo da E1.3046 (BRIEF-PEDIDO-UMA-FONTE), diff `c59d4c9b..ce2e22fd`: `bin/forge-check:12175`, `bin/forge-testes:171`, `tests/test_brief_pedido_uma_fonte.py`, `tests/mutantes/v049-brief-pedido-uma-fonte.json`, fragmento em `changelog.d/`. CI do PR 1614 no head ce2e22fd: suíte 1/10 a 10/10, baterias, mutação das specs do diff e catraca verdes.

## Gatilhos
Gatilhos: controle do Forge (gerador de brief; valor do cabeçalho lido pelas conferências e levado ao shell do executor).

## Afrouxamento
Não há afrouxamento real; é aperto. Antes, `Pedido:` levava o argumento cru (`pedido`), sem forma, inclusive o caminho dado (`docs/pedidos/p.md`); agora leva `id_impresso` (`bin/forge-check:12141-12145`), que já passou por `valor_de_shell_seguro("pedido", ...)` (`NOME_SEGURO_DE_BRIEF`, `bin/forge-check:12298`, só ASCII alfanumérico, `.`, `_`, `-`, sem `-` no início) e vira o marcador de preencher fora da forma. O marcador o selo recusa: falha fechada.

## Vermelho provado e borda
- Vermelho do autor: com a linha 12175 revertida a `{pedido}`, numa cópia da árvore do head, `tests.test_brief_pedido_uma_fonte` dá `FAILED (failures=2)` (`['Pedido: p'] != ['Pedido: v999']` e `['Pedido: p'] != ['Pedido: PREENCHER']`); no head, `OK` (3 testes).
- Bordas além das do autor (teste descartável, fora do repositório), verdes no head e vermelhas com a reversão (`FAILED (failures=4)`): `id:` com sequência de escape de terminal (ESC `[2J`), com caractere de inversão bidirecional (U+202E), com `--lote` (vira opção do `forge-fechar`) e o argumento na forma de caminho (`docs/pedidos/p.md`, antes saía o caminho no cabeçalho; agora o `id:`). Nos três primeiros sai o marcador e o caractere não chega à saída.

## id: forjado
Quem forja o `id:` precisa escrever em `docs/pedidos/`, a mesma fronteira que já decide o `comece por`, as `decisões:` e o `forge-fechar` do brief; o cabeçalho passa a concordar com eles e com `mesmo_pedido` nas conferências, sem dar a ninguém um poder novo. Sem caminho de ataque novo.

## Achados

## Sondas

## Detalhe dos achados
Sem achado no delta. Informativa, fora do delta e anterior a ele: `^id:\s*(\S+)` (`bin/forge-check:12141`) atravessa a quebra de linha quando o `id:` está vazio e pega a palavra da linha seguinte; a forma segura limita o efeito a um nome bem formado, no domínio de quem já escreve o pedido. Sem caminho de ataque; não vira cartão de segurança.

PA-7 conferido: AR-1 (dois mutantes cobrem a linha mudada, a fonte errada e o id cru), AR-2 (o ramo do marcador tem teste), AR-12 (spec bate com a linha do head); AR-3, AR-5, AR-7, AR-11 não se aplicam ao diff.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e testes locais; varredura de segredo e SAST da stack ausentes no ambiente (lacuna registrada; diff sem credencial nem configuração).
