---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-tres-casos
commit: a15eb834e0969963fc61695a4027a561afcac493
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, três casos da ferramenta de mutação (PR 2027, E900.1247)

Resumo: os casos 1 e 3 ficam dentro do autorizado, com uma recomendação no caso 1. O caso 2 passa do autorizado quando o mesmo nome curto aparece em mais de uma condição da base: a isenta que cita a condição que ficou libera a que saiu.

- ci: a15eb834e0969963fc61695a4027a561afcac493 verde
- afrouxamento real: sim · os três casos da decisão do dono de 30/12 15:24, item 1, deixam de reprovar; além deles, o caso 2 aceita a justificativa de outra condição (A1).

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-mutante`, lido também pela catraca)

## Achados
- A1 (bloqueante) bin/forge-mutante:1033 · Nome curto repetido na base: a saída aponta a primeira ocorrência, mesmo que ela continue no código. A isenta que cita a que ficou libera a apagada (saída 0), e a que cita a apagada é recusada (saída 1). Na base, as duas davam 1. Reproduzido.
- A2 (recomendado) bin/forge-mutante:221 · A exclusão vale para a pasta `tests/evals/` inteira, não só para os testes dela. Um módulo comum ali, importado por código, deixa de pedir mutante. Limite a `test_*.py` e `__init__.py`, também na linha 487. Reproduzido.

## Sondas
- S1 · base com `if ok:` em duas funções; o head tira só o segundo; isenta com o trecho do primeiro; `forge-mutante --cobertura --base HEAD~1` · espera: rc=1, apagada · obtido: rc=0, isenta · c.py:2(base)
- S2 · mesma base e mesmo head; isenta com o trecho do segundo, o que saiu; `forge-mutante --cobertura --base HEAD~1` · espera: rc=0, isenta na linha 6 · obtido: rc=1, apagada · c.py:2(base) e isenta velha

## Detalhe dos achados
**A1.** Severidade média, esforço P, dono: o autor do PR.
- Evidência: a linha 1033 escolhe, por texto, a primeira condição da base, sem olhar se ela está num trecho que o diff tirou. O ramo novo de `cruza` (linhas 902 a 904) exige que o trecho da isenta contenha essa primeira ocorrência.
- Alcance: a regra de guardas da catraca usa a mesma análise. A mesma entrada num arquivo de `hooks/` dá uma violação com o código da base e nenhuma com o do PR.
- Por que não é só o que já existia: na condição de 8 ou mais, o trecho é o próprio texto dela, igual nas duas ocorrências. Na curta, o trecho leva o contexto em volta e aponta um lugar certo do código, que aqui é o errado. Antes do PR a curta não era liberada em nenhum caso.
- Critério do próprio PR: o corpo manda reverter "se uma isenta de condição curta liberar outra condição".
- Correção mínima, na linha 1033: entre as ocorrências de mesmo texto, escolher primeiro a que está nas linhas que o diff tirou (`toca(c, h[0])` de algum hunk); sem nenhuma, a primeira, como hoje. Com um teste das duas sondas e um mutante da escolha.
- Correção conferida numa cópia descartável: S1 passa a 1 e S2 a 0, ambas na linha 6, e a catraca volta a acusar. Seguem verdes `tests/test_mutante_tres_casos.py`, `tests/test_cobertura_por_operando.py` e os 25 testes de apagada, isenta e movida da classe `Cobertura`. As outras partes da suíte não foram rodadas com ela.

**A2.** Severidade baixa, esforço P, dono: o autor do PR. O cartão I2312-1932 fala de condição dentro de arquivo de teste. Hoje a pasta só tem três testes e o `__init__.py`, então nada está descoberto agora. A guarda movida do código para a pasta continua saindo `apagada` na origem, e nomes vizinhos (`tests/evalsx/`, `tests/evals.py`, `tests/Evals/`) continuam cobrados.

**Perguntas do brief**
- Isenção de nome curto: sim, pode liberar outra condição, só no nome repetido (A1). Fora disso, conferido: trecho ao lado, parcial, repetido ou ausente é recusado; uma isenta cobre uma condição só, mesmo com trecho largo sobre duas.
- Id repetido entre specs: não esconde sobrevivente. O CI roda uma spec por perna e o diário uma por chamada; a spec nova com o id de outra já existente deu `sobreviveu` e saída 1. Passadas juntas, saída 2 sem rodar. A prova da entrega identifica a spec pelo sha256 e a catraca compara o mutante retirado pelo trecho, não pelo id.
- `tests/evals/`: pode receber código comum sem cobrança (A2).
- `LEGADO` em `tests/test_mutantes_id_unico.py`: só perdeu ids; as chaves novas são partes das antigas.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Lido: o diff inteiro de `8a868fa30419639c5442d002aaf29ddb0b61013c` ao head e quem usa a análise (catraca, CI, diário, conferência da entrega). Rodado no head: `tests/test_mutante_tres_casos.py`, `tests/test_mutantes_id_unico.py` e as classes `Conferir`, `ConferirIdRepetido` e `ValidacaoDaSpec` de `tests/test_forge_mutante.py`, verdes; o resto é o do CI. Lacuna: `gitleaks` ausente do ambiente; o diff foi lido e não traz segredo.
