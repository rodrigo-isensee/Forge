---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teto-motivo-visivel
commit: b0ae46b8d50c73179789bbbe3a06fcdd4d705a4c
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.765, PR 1281, revalidação, volta 4)

Gatilhos: controle do Forge (`bin/forge_tamanho.py`, exceção do teto H1 lida do corpo do PR)

## Delta lido
`forge-check parecer delta` de `a62a6dd6..b0ae46b8`. No domínio entra só `bin/forge_tamanho.py`: o `BLOCO_HTML` novo, o prefixo de contêiner e o escape no título da definição de link em `INVISIVEL`, o rótulo de referência em `DESTINO_DE_LINK` e o `corpo_visivel`. Os mutantes e `tests/test_forge_tamanho.py` ficam fora do domínio. A rodada anterior fica no git (d616503f).

## Achados anteriores
- A3 (escape no título): resolvido. S10 e S11 dão `False` no head (`bin/forge_tamanho.py:32`).
- A4 (definição em contêiner): resolvido. S12 e S13 dão `False` (`bin/forge_tamanho.py:31`).
- A5 (`[][r]`): resolvido. S14 dá `False`. `[motivo][r]` e o código inline no motivo seguem `True` (`bin/forge_tamanho.py:35`).

## Achados
- A6 (bloqueante) bin/forge_tamanho.py:23 · `BLOCO_HTML` só reconhece o bloco HTML na margem. Em item de lista, a regex converte o `` `<!--` `` em letras por causa da crase, mas no GitHub o bloco HTML vence a crase e o comentário esconde a linha do teto, que mesmo assim libera o teto. explorável: S15

## Sondas
- S15 · tem_motivo('- <div>\n  `<!--`\n  teto: excedido, 180 linhas, x\n', 180) e o corpo no gh api markdown (gfm) · espera: False (render sem a linha) · obtido: True; render `<ul><li><div>` e a crase, sem a linha
- S16 · tem_motivo('1. <div>\n   `<!--`\n\n   teto: excedido, 180 linhas, x\n', 180) e o render (gfm) · espera: False · obtido: True; render sem a linha
- S17 · tem_motivo('* <p>\n  `<!--`\n  teto: excedido, 180 linhas, x\n', 180) e o render (gfm) · espera: False · obtido: True; render sem a linha

## Detalhe do achado
O A6 repete o A4 na correção nova: falta ao `BLOCO_HTML` o mesmo prefixo de contêiner que a definição de link ganhou. Caminho: o autor do corpo do PR declara a exceção do H1 numa linha que o dono não vê ao ler o PR renderizado. Mesmo assim, `tamanho_na_abertura`, a catraca e o `forge_pronto` aceitam a exceção. Severidade média (a linha some). Esforço P. Dono: tech-lead (autor da E1.715).

Correção mínima: em `BLOCO_HTML`, trocar `^ {0,3}<` pelo mesmo prefixo de contêiner de `INVISIVEL`, aceito antes do `<`: `^(?:[ \t]*(?:>|[-*+][ \t]|\d{1,9}[.)][ \t]))*[ \t]*<`. Testar a lista com `-`, com `*` e numerada, com e sem linha em branco no item (S15 a S17). A citação (`> <div>` com `>` em cada linha) já dá `False` hoje e serve de controle.

## O que não é achado
- Bloco HTML que a regex vê e o render não vê (linha que começa com `<` dentro de parágrafo, `<?` que atravessa linha em branco, bloco de código recuado): nesse caso o código inline não vira letras e `INVISIVEL` remove mais. O erro barra, não libera. No render, a citação com `<div>` seguida de linha preguiçosa e o bloco recuado mostram a linha, e o controle dá `True`, o que está correto.
- Custo das regexes novas: entradas de 40 mil a 60 mil repetições (prefixo de citação, marcador de lista, marcador numerado, `<pre>` sem fechar, crases) rodam em menos de 0,02 s cada.

## Verificações
- ci: b0ae46b8d50c73179789bbbe3a06fcdd4d705a4c verde (`gh pr checks 1281`: suíte 1 a 10/10, baterias, instalação, catraca (conferência) e teto de pulados em `pass`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`).
- `python3 -m unittest tests.test_forge_tamanho tests.test_catraca.TamanhoNoTextoDoPr` (FORGE_SUITE_PROCS=1): 64 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Render conferido pela API de markdown do GitHub (gratuita, só com as sondas sintéticas). Sem varredura de segredos no PATH (lacuna; o delta não traz credencial).
