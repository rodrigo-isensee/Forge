---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teto-motivo-visivel
commit: a62a6dd60bb7a472a7bf3de390f866c18910fd59
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (E1.741, PR 1281, revalidação)

Gatilhos: controle do Forge (`bin/forge_tamanho.py`, exceção do teto H1 lida do corpo do PR)

## Delta lido
`forge-check parecer delta` de `80270cb0..a62a6dd6`: no domínio, só `bin/forge_tamanho.py` (`INVISIVEL`, `CODIGO_INLINE`, `DESTINO_DE_LINK`, `LETRAS_EM_BRANCO`, `corpo_visivel`, `motivo_visivel`, `linha_de_motivo`). Mutantes e `tests/test_forge_tamanho.py` ficam fora do domínio. A rodada anterior fica no git.

## Achados anteriores
- A1 (formas que o render some): resolvido. S1 a S5 dão `False` no head (`bin/forge_tamanho.py:20-27`).
- A2 (motivo vazio para o leitor): resolvido para as formas provadas. S6 a S9 dão `False` (`bin/forge_tamanho.py:90-92`). Os controles legítimos (acento, código inline) seguem `True`.

## Achados
- A3 (bloqueante) bin/forge_tamanho.py:27 · O título da definição de link não respeita o escape: `\"` ou `\)` fecha o título na regex, mas não no GitHub. A linha do teto que vem depois continua escondida e libera o teto (S10, S11).
- A4 (bloqueante) bin/forge_tamanho.py:26 · A definição de link só sai na margem (`^ {0,3}\[`). Dentro de item de lista ou de citação (com a linha preguiçosa), o GitHub também a esconde, e a linha do teto da continuação libera o teto (S12, S13).
- A5 (bloqueante) bin/forge_tamanho.py:29 · `DESTINO_DE_LINK` só cobre a forma inline `](...)`. Um link por referência sem texto (`[][r]`) aparece vazio no render, mas o rótulo `r` conta como letra visível (S14).

## Sondas
- S10 · tem_motivo('[r]: https://x "a\\"\nteto: excedido, 180 linhas, x"\n', 180) e o corpo no gh api markdown (gfm) · espera: False (render vazio) · obtido: True; render vazio
- S11 · tem_motivo('[r]: https://x (a\\)\nteto: excedido, 180 linhas, x)\n', 180) e o corpo no gh api markdown (gfm) · espera: False (render vazio) · obtido: True; render vazio
- S12 · tem_motivo('- [r]: https://x "a\n  teto: excedido, 180 linhas, x"\n', 180) e o corpo no gh api markdown (gfm) · espera: False · obtido: True; render só com o item vazio
- S13 · tem_motivo('> [r]: https://x "a\nteto: excedido, 180 linhas, x"\n', 180) e o corpo no gh api markdown (gfm) · espera: False · obtido: True; render só com a citação vazia
- S14 · tem_motivo('teto: excedido, 180 linhas, [][r]\n\n[r]: https://x\n', 180) e o corpo no gh api markdown (gfm) · espera: False · obtido: True; render com âncora sem texto

## Detalhe dos achados
Os três achados têm o mesmo caminho do A1 e do A2. O autor do corpo do PR declara a exceção do H1 de um jeito que o dono, lendo o PR renderizado, não vê, ou vê sem motivo. Mesmo assim, `tamanho_na_abertura`, a catraca e o `forge_pronto` aceitam a exceção. Severidade: média no A3 e no A4 (a linha some), baixa a média no A5 (a linha aparece sem motivo). Esforço P em cada um. Dono: tech-lead (autor da E1.715).

**A3.** Correção mínima: no título, aceitar o escape, como já se faz no rótulo. `"(?:[^"\\]|\\.)*(?:"|\Z)`, `'(?:[^'\\]|\\.)*(?:'|\Z)` e `\((?:[^)\\]|\\.)*(?:\)|\Z)`. Teste para cada forma (S10, S11).

**A4.** Correção mínima: aceitar, antes do `[`, o prefixo de contêiner. Isso inclui `>` repetido com espaços (citação, também aninhada) e marcador de lista (`-`, `*`, `+`, ou número com `.` ou `)`), seguidos de espaço. O título que continua nas linhas seguintes segue escondido até fechar, mesmo em linha preguiçosa sem `>`, ou com o recuo do item. Teste para lista com marcador, lista numerada e citação (S12, S13).

**A5.** Correção mínima: em `DESTINO_DE_LINK`, tirar também o rótulo da referência (`\]\[[^\]]*\]`), para que `[][r]` fique vazio e `[texto][r]` continue com `texto`. Para manter o critério que já vale na forma inline, tirar também a imagem por referência (`!\[[^\]]*\]\[[^\]]*\]`). Teste com `[][r]` (barra) e `[motivo][r]` (passa).

## O que não é achado
- Imagem por referência com texto alternativo (`![x][r]`): o render mostra a imagem. Não é linha escondida. Fica só como coerência dentro do A5.
- Código inline em várias linhas e bloco de código: o render mostra o texto. A regex de uma linha só erra para o lado que barra.
- Crase que a regex lê como código em torno de `<!--`: no GitHub, o bloco HTML que abre a linha vence a crase. A regex esconde mais do que o render, então barra, não libera.

## Verificações
- ci: a62a6dd60bb7a472a7bf3de390f866c18910fd59 verde (`gh pr checks 1281`: suíte 1 a 10/10, baterias, instalação, catraca (conferência) e teto de pulados em `pass`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`).
- `python3 -m unittest tests.test_forge_tamanho tests.test_catraca.TamanhoNoTextoDoPr` (FORGE_SUITE_PROCS=1): 62 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Render conferido pela API de markdown do GitHub (gratuita, sem dado do projeto). Sem varredura de segredos no PATH (lacuna; o delta não traz credencial).
