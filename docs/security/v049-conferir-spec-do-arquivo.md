---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-conferir-spec-do-arquivo
commit: cb75327556c36135066cf1e8b475678fbe3ce2e8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (PR 1678, conferir as specs do arquivo tocado)

Revalidação da etapa E1.3490, só o delta das voltas 1 e 2. A rodada anterior (E1.3454, no `f883757d`) está no git.

**Há afrouxamento real: não.** O delta não muda o comportamento de `bin/forge-mutante`, só texto, e nenhuma guarda de spec ficou mais frouxa.

## Gatilhos
Gatilhos: controles do Forge (`bin/forge-mutante`, que a catraca e o `bin/forge-abrir-pr` usam).

## Revalidação
Delta lido: `f883757d..cb753275`, por `forge-check parecer delta`, mais os testes e as specs do mesmo intervalo.

| Arquivo | O que mudou | Efeito na guarda |
|---|---|---|
| `bin/forge-mutante:1369` | só o texto de documentação da função `conferir` | nenhum: a árvore sintática das duas versões é igual quando se tira esse texto |
| `tests/mutantes/v049-mutante-ancora-trecho-do-dono-2.json` | só o campo `guarda` de um mutante | nenhum: `de`, `para` e `testes` iguais |
| `tests/mutantes/v049-mutante-arvore.json` | só o campo `guarda` de um mutante | nenhum: `de`, `para` e `testes` iguais |
| `tests/test_forge_mutante.py:1995` | duas asserções a mais, nenhuma removida | mais apertado: a spec nova e velha sai 1 mesmo sem arquivo tocado |

A mensagem de sucesso mudou na volta 1 e voltou ao texto aprovado na volta 2: no intervalo, a diferença é zero.

## Achados
- A1 (recomendado) bin/forge-mutante:1399 · não explorável: segue aberto, sem mudança no delta. Spec alheia com JSON fundo demais ou inteiro enorme sai 2 sem o nome dela. Falha fechada.
- A2 (recomendado) bin/forge-mutante:1308 · não explorável: segue aberto, sem mudança no delta. Sem `--rev`, a spec com nome fora do UTF-8 some em silêncio; com `--rev HEAD`, sai 2.
- A3 (recomendado) bin/forge-mutante:1406 · não explorável: segue aberto, sem mudança no delta. O nome da spec sai cru na mensagem; o rc segue 1 ou 2.
- A4 (recomendado) bin/forge-mutante:1321 · não explorável: segue aberto, sem mudança no delta. Com `--rev HEAD`, cada spec é lida do commit duas vezes; é custo de tempo, não ataque.

## Sondas

## Detalhe dos achados
Os quatro são os da rodada anterior, com a mesma severidade (baixa ou informativa), esforço P e dono `tech-lead`. As linhas de A1 e A3 andaram uma posição, porque o texto de documentação ganhou uma linha. A decisão técnica de 23/12 13:37 no pedido os deixou nas ideias, fora deste PR. Nenhum achado novo no delta.

## Provas
- CI no `cb753275`: suíte em 10 partes, mutação das seis specs do diff, instalação, verificações longas e catraca verdes. `bateria (pareceres)` e `bateria` vermelhas; o log da primeira cita só parecer desatualizado ou com publicação divergente, e a segunda cai por causa dela.
- Local: comparação das árvores sintáticas das duas versões de `bin/forge-mutante`. Não rodei teste, suíte nem mutação aqui, nem repeti as sondas da rodada anterior.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão por leitura; nenhuma varredura automática foi rodada, porque o delta não traz dependência, segredo nem workflow.
