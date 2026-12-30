---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-tres-casos
commit: 874f360323b690cb1877b10fdd7db7c357fbf14e
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, três casos da ferramenta de mutação (PR 2027, E900.1273, volta 1)

Resumo: A1 e A2 fecharam com as sondas da volta anterior, na ferramenta e na catraca. O limite declarado no PR não é só imprecisão da linha mostrada: nas duas situações, a isenta da condição que ficou ainda libera a que saiu (A3).

- ci: 874f360323b690cb1877b10fdd7db7c357fbf14e verde
- afrouxamento real: sim · os três casos da decisão do dono de 30/12 15:24, item 1, deixam de reprovar; além deles, o caso 2 ainda aceita a justificativa de outra condição quando o diff toca mais de uma cópia do nome curto (A3).

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-mutante`, lido também pela catraca)

## Achados
- A3 (bloqueante) bin/forge-mutante:1043 · Com duas ou mais cópias do nome curto tocadas pelo diff, a escolha da que saiu é palpite, e a isenta da que ficou libera a apagada: saída 0 e catraca sem violação. Na base, saída 1 e uma violação. Reproduzido.

## Sondas
- S1 · base com `x = 1 if ok else 2` e, na linha seguinte, `y = 1 if ok else 9`; head com `x = 3 if ok else 2` e `y = 1`; isenta com o trecho de x; `forge-mutante --cobertura` · espera: rc=1, apagada · obtido: rc=0, isenta na linha 2 da base
- S2 · base com `if ok:` em duas funções; o head move a primeira para o fim e tira o `if ok:` da segunda; isenta com o trecho da primeira; `forge-mutante --cobertura` · espera: rc=1, apagada · obtido: rc=0, isenta na linha 2 da base

## Detalhe dos achados
**A1 fechado.** `bin/forge-mutante`, linhas 997 a 1007 e 1039 a 1042: a isenta da que ficou dá saída 1, a da que saiu dá saída 0 na linha certa, e a catraca acusa a violação. Teste: `test_nome_curto_repetido_so_a_isenta_da_que_saiu_vale`.

**A2 fechado.** `bin/forge-mutante`, linhas 222, 223 e 489: só `test_*.py` e `__init__.py` ficam de fora; o módulo comum da pasta voltou a sair `sem mutante`, e os nomes vizinhos seguem cobrados. Teste: `test_modulo_comum_da_pasta_de_avaliacao_segue_codigo`.

**A3.** Severidade média, esforço P, dono: o autor do PR. É o resto da causa do A1, nas linhas que esta volta mudou.
- Evidência: S1 e S2 rodadas na base, no head e na catraca, com o arquivo em `hooks/`. A isenta da que saiu, que seria a certa, é recusada nas duas.
- Caminho: quem abre o PR retira uma condição de controle e justifica outra de mesmo nome. A ferramenta e a catraca passam, e a linha mostrada a quem revisa é a errada. Pode ser engano ou intenção. O review humano do diff continua, por isso não é alta.
- Mesma causa, sem empate: se uma cópia sai e a outra é editada no mesmo trecho, a saída aponta a editada como a que saiu. Desempatar melhor não resolve.
- Critério do próprio PR: reverter "se uma isenta de condição curta liberar outra condição".
- Correção mínima, antes da linha 1043: se a condição tem menos de 8 não brancos e o diff toca mais de uma cópia dela na base, nenhuma isenta vale e ela segue `apagada`, como antes do PR. Com uma só tocada, as outras estão intactas e a escolha é certa.
- Custo: duas esperas de `test_nome_curto_repetido_so_a_isenta_da_que_saiu_vale` mudam, as da isenta da que saiu nos casos "na linha mexida" e "editada", que passam a `apagada`. Pede também um teste das duas sondas e um mutante da recusa.
- Correção conferida numa cópia descartável: S1, S2 e a variante editada passam a `apagada`, com violação na catraca. No teste do PR, só as duas esperas citadas mudam. O resto da suíte não foi rodado com ela.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Lido: o delta de `a15eb834e0969963fc61695a4027a561afcac493` ao head. Rodado no head: `tests/test_mutante_tres_casos.py`, 11 testes verdes; o resto é o do CI. Lacuna: `gitleaks` ausente do ambiente; o delta foi lido e não traz segredo.
