---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teto-motivo-visivel
commit: 80270cb0048bf8b08a41c21a918f7d2ce21d4e09
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (E1.729, PR 1281)

Gatilhos: controle do Forge (`bin/forge_tamanho.py`, exceção do teto H1 lida do corpo do PR; `tests/catraca.py`, `pr-texto`)

## Escopo lido
Diff do PR `e098df6c..80270cb0`: `bin/forge_tamanho.py:16,70-81`, `tests/catraca.py:2251-2255`, `tests/mutantes/v049-teto-motivo-visivel.json`, specs alinhadas (`v0474-h1-ferramenta.json` M17, `v048-f5-tamanho-resto.json` M6), testes novos em `tests/test_forge_tamanho.py` e `tests/test_catraca.py`. Consumidores de `tem_motivo`: `bin/forge_tamanho.py:86,138` e `bin/forge_pronto.py:76`.

## Achados
- A1 (bloqueante) bin/forge_tamanho.py:16 · Só o comentário HTML sai do corpo; outras formas que o GitHub não renderiza seguem liberando o teto com a linha invisível: título de definição de link em várias linhas, `<?...?>`, `<!X...>` e `<![CDATA[...]]>` (S1 a S5).
- A2 (bloqueante) bin/forge_tamanho.py:15 · O motivo que o leitor vê vazio passa: o `\S` aceita caractere de largura zero, entidade (`&nbsp;`, `&#8203;`), tag vazia ou desconhecida e link sem texto (S6 a S9); a E1.715 pede motivo visível e não vazio.

## Sondas
- S1 · tem_motivo('[r]: https://x "a\nteto: excedido, 180 linhas, x"\n', 180) e o corpo no gh api markdown (gfm) · espera: False (render vazio) · obtido: True; render vazio
- S2 · tem_motivo('[r]: https://x (a\nteto: excedido, 180 linhas, x)\n', 180) e o corpo no gh api markdown (gfm) · espera: False (render vazio) · obtido: True; render vazio
- S3 · tem_motivo('<?x\nteto: excedido, 180 linhas, x\n?>\n', 180) e o corpo no gh api markdown (gfm) · espera: False (render vazio) · obtido: True; render vazio
- S4 · tem_motivo('<!X\nteto: excedido, 180 linhas, x\n>\n', 180) e o corpo no gh api markdown (gfm) · espera: False (render vazio) · obtido: True; render vazio
- S5 · tem_motivo('<![CDATA[\nteto: excedido, 180 linhas, x\n]]>\n', 180) e o corpo no gh api markdown (gfm) · espera: False (render vazio) · obtido: True; render vazio
- S6 · tem_motivo('teto: excedido, 180 linhas, U+200B\n', 180) e o corpo no gh api markdown (gfm) · espera: False · obtido: True; render com motivo invisível
- S7 · tem_motivo('teto: excedido, 180 linhas, &nbsp;\n', 180) (idem com '&#8203;') e o corpo no gh api markdown (gfm) · espera: False · obtido: True; render com motivo em branco
- S8 · tem_motivo('teto: excedido, 180 linhas, <x>\n', 180) e o corpo no gh api markdown (gfm) · espera: False · obtido: True; render com motivo vazio (tag removida)
- S9 · tem_motivo('teto: excedido, 180 linhas, [](#)\n', 180) (idem com '<b></b>') e o corpo no gh api markdown (gfm) · espera: False · obtido: True; render com âncora ou negrito sem texto

## Detalhe dos achados
**A1.** Evidência: `bin/forge_tamanho.py:16` (só `<!--...-->`) e `:74`. Caminho: quem escreve o corpo do PR (o agente autor) põe a linha `teto: excedido, <n> linhas, <motivo>` dentro de uma construção que a renderização do GitHub some; `tamanho_na_abertura`, a catraca e o `forge_pronto` aceitam a exceção do H1 sem que o dono, que lê o PR renderizado, veja o pedido de exceção. É a mesma classe que o PR conserta (linha invisível), por outra porta. Severidade: média (afrouxa em silêncio um controle do processo; sem dado nem segredo). Correção mínima: tirar do corpo, antes da busca, além do comentário, as quatro formas provadas: (1) instrução de processamento `<?` até `?>`; (2) declaração `<!` seguido de letra até `>`; (3) `<![CDATA[` até `]]>`; (4) a definição de link de referência (linha que abre com até 3 espaços, `[rótulo]:` e destino) com o título que continua nas linhas seguintes até fechar a aspa ou o parêntese; cada uma, sem fechamento, esconde até o fim, como o comentário. Um teste por forma (S1 a S5) em `test_motivo_escondido_em_comentario_html_nao_conta` ou irmão, e mutante por guarda nova. Esforço P. Dono: autor da E1.715 (tech-lead).

**A2.** Evidência: `bin/forge_tamanho.py:15` (`[ \t]*\S` aceita qualquer não branco). Caminho: o autor declara a exceção com a linha visível mas o motivo que o leitor vê é vazio; o cartão TETO-EXCEDIDO-MOTIVO-VAZIO e a E1.715 (pedido v049, linha 164) pedem o motivo visível e não vazio. Severidade: baixa a média (a linha aparece, mas sem a justificativa que o dono precisa para julgar). Correção mínima: medir o motivo depois de tirar tags HTML (`<...>`), entidades (`&...;`), link ou imagem sem texto (`[](...)`, `![](...)`) e caracteres de formato Unicode (categoria Cf, que inclui U+200B a U+200D, U+2060 e U+FEFF), e exigir ao menos um caractere alfanumérico no que sobra. Testes S6 a S9 como casos que barram e o motivo legítimo com acento ou pontuação como controle. Esforço P. Dono: tech-lead.

## O que não é achado
- `<details>` recolhido: o leitor vê o resumo e abre com um clique; a linha aparece no render. Bloco de código, `<style>`, `<script>`, `<textarea>` e `<div hidden>`: o GitHub mostra o texto (escapado ou sem o atributo), conferido no render.
- Comentário com `--!>` ou `<!-->`: a regex trata como sem fechamento e esconde mais do que o GitHub; erra para o lado que barra, nunca libera.
- Isenção da catraca (`tests/mutantes/v049-teto-motivo-visivel.json`, `isentas`): `forge-mutante --cobertura --base e098df6c` usa-a só na condição apagada `tests/catraca.py:2254(base)`; a condição vive agora em `bin/forge_tamanho.py:76`, mutada pelo TMV-M3 e pelo M6 de `v048-f5-tamanho-resto.json` (`de` único no arquivo). A isenta só vale no diff que a traz (depois sai `isenta fora do diff`) e casa o trecho dentro do nó; `tests/catraca.py` não tem mais o trecho. Não abre caminho.
- `tests/catraca.py:2254` imprime a linha de `linha_de_motivo`, que não é `None` ali porque `tamanho_na_abertura` já recusou o corpo sem motivo.

## Verificações
- `python3 -m unittest tests.test_forge_tamanho tests.test_catraca.TamanhoNoTextoDoPr` (FORGE_SUITE_PROCS=1): 59 testes, OK.
- `gh pr checks 1281` no head 80270cb0: suíte 1 a 10/10, baterias, instalação, catraca (conferência) e teto de pulados em `pass`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Render conferido pela API de markdown do GitHub (gratuita, sem dado do projeto). Sem varredura de segredos no PATH (lacuna; o diff não traz credencial).
