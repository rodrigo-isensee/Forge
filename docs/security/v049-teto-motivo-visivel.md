---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teto-motivo-visivel
commit: e1f145fea4456579de9353f724ff624b0cc61bd4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.770, PR 1281, revalidação, volta 5)

Gatilhos: controle do Forge (`bin/forge_tamanho.py`, exceção do teto H1 lida do corpo do PR)

## Delta lido
`forge-check parecer delta` de `b0ae46b8..e1f145fe`. No domínio entra só `bin/forge_tamanho.py`: a constante `CONTEINER` (linha 23), usada agora pelo `BLOCO_HTML` (linhas 25 a 27) e pela definição de link em `INVISIVEL` (linha 34, mesma expressão de antes). Os mutantes e `tests/test_forge_tamanho.py` ficam fora do domínio. A rodada anterior fica no git (1aa661c7).

## Achados anteriores
- A6 (bloco HTML em item de lista): resolvido. S15, S16 e S17 dão `False` no head (`bin/forge_tamanho.py:26`). Variantes também dão `False`: `+`, tabulação depois do marcador, `> - <div>` aninhado, `1)` com `<span>`, bloco HTML no 2º parágrafo do item e citação com `>` vazio. Os controles de linha visível (item de lista simples, código inline no parágrafo de cima) seguem `True`.

## O que não é achado
- O `CONTEINER` aceita recuo livre (`[ \t]*`), mais largo que o limite de 3 espaços do GitHub. O bloco de código recuado vira bloco HTML na regex. Com isso, o código inline não vira letras e o `INVISIVEL` remove mais. O erro barra, não libera.
- Custo: entradas de 30 mil a 60 mil repetições (marcadores `- `, `1. `, `- \t `, espaços, `> ` antes de `<div` e 40 mil linhas `- <a`) rodam em até 0,023 s cada.

## Verificações
- ci: e1f145fea4456579de9353f724ff624b0cc61bd4 verde (`gh pr checks 1281`: suíte 1 a 10/10, baterias, instalação, `catraca (conferência)` e teto de pulados em `pass`). Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono. O `catraca` em `fail` vem da rodada 47813518428, vencida no mesmo head pela 47813529148, cujo log diz "esta não decide".
- `python3 -m unittest tests.test_forge_tamanho tests.test_catraca.TamanhoNoTextoDoPr` (FORGE_SUITE_PROCS=1): 65 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. As sondas rodaram localmente sobre o head. O render das sondas S15 a S17 foi conferido na rodada anterior e o delta não mexe nele. Sem varredura de segredos no PATH (lacuna; o delta não traz credencial).
