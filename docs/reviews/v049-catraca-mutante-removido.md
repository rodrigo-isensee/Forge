---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-mutante-removido
commit: cf773ffdb3201833f056fb211a7efb906df8e69b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, a catraca acusa o mutante retirado (PR 1897, E1.4277)

## Achados
- A4 (recomendado) tests/catraca.py:1251 · a 1ª passada não vê as specs fora do diff como base: tirar o mutante de A e copiar para a spec editada o da vizinha B, de mesmo trecho e já declarado fora do diff, passa calado. Reproduzido. Nela, aceitar só o mesmo ponto; a substituta fica para a 2ª.

## Parecer
Aprovado. O bloqueante da primeira rodada fechou. Quem revisou não escreveu o código.

- ci: cf773ffdb3201833f056fb211a7efb906df8e69b verde

Delta lido: de 761e04fe a cf773ffd, em `tests/catraca.py`, `tests/test_catraca.py` e nas duas specs do item.

**afrouxamento real: não.** O delta só tira casos do que contava como cobertura, então a regra recusa mais do que antes. Nenhuma outra regra da catraca mudou.

**Achados anteriores.**

| Achado | Estado | Prova |
|---|---|---|
| A1, trocas só encostadas | fechado | as três sondas do parecer anterior, com as mesmas specs reais, agora barram |
| A2, mesmo trecho com troca em outra guarda | fechado, salvo a variante do A4 | as sondas da segurança com `est-m12-atributos.json` e `conferente-inconsistente.json` barram |
| A3, busca repetida nas outras specs | fechado | a leitura fica guardada por arquivo, com teste que conta uma chamada |

**Por que o A4 não bloqueia.** Ele não dá poder novo: o PR já declara que uma substituta de mesmo trecho cobre sem que se julgue o ponto dela, e quem quisesse calar a regra faria isso com qualquer troca. A cópia aparece no diff da spec. Mas contraria a frase do PR de que a substituta é ausente da base.

**Simplificação da condição.** O autor mediu com uma forma de `_mesmo_ponto` e depois a encurtou. As duas dão o mesmo resultado em 2025 pares de faixas, todos os possíveis com pontas de 0 a 8, e nas cinco sondas. Com pontas inteiras, `a < d + 1` é `a <= d`, então nenhum veredito muda.

**Medida de falsos positivos.** O registro do autor confere com o corpo do PR: 85 merges, 2 acusados (PRs 1153 e 1598), nenhum entre os 60 mais recentes. Refiz nove deles com o código final, incluídos os dois acusados, e o resultado foi o mesmo.

**Tamanho: dentro do teto.** `tests/catraca.py` soma 88 linhas no PR (81 a mais, 7 a menos). O PR inteiro tem 748 a mais e 7 a menos; o resto é teste, spec, parecer e fragmento.

**Tempo no CI: deve caber.** O job da conferência tem teto de 10 min e levou 50 s neste PR, ainda com o script da base, sem a regra nova. Nos dois merges acusados a regra levou 73 e 81 s aqui, com carga acima de 20 em 4 núcleos; os processos do git usaram cerca de 4 s de CPU. Mesmo somando o pior tempo local, sobra folga.

**Testes.** `tests.test_catraca.MutanteRemovido`: 26 testes, OK. A suíte e a mutação das duas specs são as do CI deste commit.

**Não verificado.** O tempo da regra no próprio CI, que só a usa depois do merge, e uma promoção com centenas de specs. A amostra de 85 merges não foi refeita inteira.
