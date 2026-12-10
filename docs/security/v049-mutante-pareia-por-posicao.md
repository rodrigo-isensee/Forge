---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-pareia-por-posicao
commit: 783d3c349f0d791261a010c750ebebb49963caa2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.852, PR 1297)

Gatilhos: controle do Forge (analisador de cobertura `forge-mutante --cobertura`, specs de mutantes de guarda)

## Escopo lido
Diff `399f3d81..783d3c34`: `bin/forge-mutante:57-58,715-730,741,751`, `tests/mutantes/guarda-sem-mutante-7.json` (realinho da guarda do hunk), `tests/mutantes/guarda-sem-mutante-9.json` (saída da guarda "velha do hunk só se ficou faltando"), `tests/mutantes/v049-mutante-pareia-por-posicao.json`, `tests/test_forge_mutante.py:1127-1168`, `changelog.d/`. Lidos também `analisar_com_textos` inteiro (`bin/forge-mutante:738-770`) e `toca` (`:670`).

## Conclusão
- Guarda apagada não passa como editada além do que já passava: o desconto continua limitado a uma nova por velha e a uma velha por nova (`bin/forge-mutante:727`, conjuntos `soltas_v`/`soltas_n`), exige `parecidas > 0` e nunca leva a falta abaixo de zero (`falta[v[0]]` checado antes de cada desconto). O número de apagadas descontadas por hunk segue limitado ao de novas do hunk, como no `zip`. A sonda em cópia descartável (velho `zip` reimplementado contra `descontar_editadas`) mostra que o algoritmo novo só desconta o que o antigo já descontava numa ordem das novas que o autor controla: com a nova sem relação, 1 apagada nos dois; com a nova de nome em comum antes ou depois de uma sem relação, 0 no novo e 0 no antigo na ordem favorável. Não abre capacidade nova ao autor; corrige a apagada falsa do cartão.
- O empate e a gula erram para o lado seguro: o pareamento guloso por nota pode achar menos pares que o máximo, o que deixa mais apagadas (falha fechada), nunca menos.
- A saída da guarda "velha do hunk só se ficou faltando" de `guarda-sem-mutante-9.json` não abre guarda sem prova: o filtro de falta foi para `bin/forge-mutante:727` (`and falta[v[0]] and`), guardado pelo mutante da falta de `tests/mutantes/v049-mutante-pareia-por-posicao.json` (troca `and falta[v[0]] and parecidas`); a cobertura do diff dá `coberta · bin/forge-mutante:727` (relação, ambos os soltos e a falta) e `coberta · bin/forge-mutante:751` (o hunk), e a apagada do `if` velho (`:739(base)`) sai isenta com motivo que aponta para a condição coberta, a única isenta da spec.
- Os mutantes de `tests/mutantes/v049-mutante-pareia-por-posicao.json` (4), o realinhado de `guarda-sem-mutante-7.json` (`bin/forge-mutante:751`) e o de relação de `guarda-sem-mutante-9.json` (`bin/forge-mutante:727`) morrem no head; os trechos `de` são únicos no arquivo (a cobertura os casa). Os 50 testes de `Cobertura` passam no head.
- Testes novos sem `skip`, `expectedFailure` nem variável de ambiente que decida o que testa; os casos de abuso do cartão (nova sem relação antes da editada, ordem trocada, cópias idênticas, uma nova para duas velhas) estão em `tests/test_forge_mutante.py:1140-1168`.
- CI do PR verde em todos os checks exigidos, instalação inclusa (conferido no `gh pr checks 1297`, run do head que só acrescenta o parecer de review sobre 783d3c34).

## Achados
- A1 (recomendado) bin/forge-mutante:723 · não explorável: `descontar_editadas` monta e ordena todos os pares velha×nova do hunk (quadrático, `parecidas` 2x por par); medido 1500×1500 em 40 s e 3000×3000 em 123 s e 1 GB. Só o autor roda, falha fechada. Tokenize uma vez e descarte nota 0 antes de ordenar.

## Sondas

## Detalhe dos achados
A1: evidência `bin/forge-mutante:723-727`; o `zip` antigo era linear. Com o teto de 5000 condições por arquivo (`bin/forge-mutante:168`) e um hunk que reescreve um arquivo grande (o maior do repositório tem 3007 condições), a rodada leva minutos e passa de 1 GB. Caminho de ataque: nenhum que ganhe algo; a cobertura é PQ do autor, não job do CI, e lentidão não dá veredito verde. Severidade: informativa. Correção mínima: calcular `set(re.findall(r"\w+", ...))` uma vez por condição e só ordenar os pares com interseção não vazia. Esforço P. Dono: `tech-lead` (autor do cartão).

Fora do delta (G1.2, vira cartão, não achado): `parecidas` conta palavra-chave e constante da linguagem (`None`, `not`, `is`, `True`) como nome em comum, então `x is None` e `y is None` contam como a mesma condição editada; é anterior a este PR e vale igual no `zip`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `forge-mutante` (spec do pedido, guardas 7 e 9 pelos ids, `--cobertura --base`), testes da classe `Cobertura`, sonda e medida num script numa pasta temporária. A varredura de segredos não se aplica (diff de código do analisador, testes e JSON, sem credencial).
