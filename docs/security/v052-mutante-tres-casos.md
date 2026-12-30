---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-tres-casos
commit: 5d76ee3745eb7f5d1575cf4d73dbfc073bf6b916
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, três casos da ferramenta de mutação (PR 2027, E900.1304, volta 2)

Resumo: o A3 fechou com as mesmas sondas, na ferramenta e na catraca. A regra nova conta só as cópias com linha tocada e mede só uma delas, e por isso restam duas passagens da mesma causa (A4 e A5). A correção é uma só, no mesmo ponto, e foi conferida.

- ci: 5d76ee3745eb7f5d1575cf4d73dbfc073bf6b916 verde
- afrouxamento real: sim · os três casos da decisão do dono de 30/12 15:24, item 1, deixam de reprovar; além deles, a justificativa da cópia que ficou ainda libera a que saiu em A4 e A5.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-mutante`, lido também pela catraca)

## Achados
- A4 (bloqueante) bin/forge-mutante:1046 · A cópia que sai sem ter linha tocada não entra na contagem: a isenta da cópia que ficou libera a que saiu, com saída 0 e catraca sem violação. Na base, saída 1 e uma violação. Reproduzido.
- A5 (bloqueante) bin/forge-mutante:1046 · O limite de 8 mede só a cópia mostrada. Se ela é escrita mais longa que a que saiu, a dúvida não vale e a isenta da que ficou libera a outra. Com três cópias, saída 0 e catraca sem violação; na base, saída 1 e uma violação. Reproduzido.

## Sondas
- S1 · base com `if ok:` em duas funções; o head só insere linhas, que tornam texto o `if ok:` da segunda; isenta com o trecho da primeira; `forge-mutante --cobertura` · espera: rc=1, apagada · obtido: rc=0, isenta na linha 2 da base
- S2 · a mesma saída da segunda, com a primeira (`x = 1 if ok else 2`) mantida e só o número da linha trocado; isenta com o trecho da primeira; `forge-mutante --cobertura` · espera: rc=1, apagada · obtido: rc=0, isenta na linha 2 da base
- S3 · base com `not okay`, `not (okay)` e `not okay`; o head mexe na linha da segunda, que fica, e tira a terceira; isenta com `not (okay)`; `forge-mutante --cobertura` · espera: rc=1, apagada · obtido: rc=0, isenta na linha 10 da base

## Detalhe dos achados
**A3 fechado.** `bin/forge-mutante`, linhas 1041 a 1048, commit 3ff72021e: mesmo trecho, movida e editada saem `apagada`, com saída 1 e uma violação na catraca, seja a isenta da que ficou ou da que saiu. Teste: `test_nome_curto_com_duas_copias_tocadas_nao_aceita_isenta`.

**A4 e A5.** Severidade média, esforço P, dono: o autor do PR.
- Caminho: o mesmo do A3. Quem abre o PR retira uma condição de controle e justifica outra de mesmo nome; as duas conferências passam e a linha mostrada é a errada. O review humano do diff continua, por isso não é alta.
- Origem: a correção que este papel propôs na volta 1 dizia que, com uma cópia só tocada, as outras estão intactas. O A4 mostra que não: a premissa era deste parecer, e o autor a seguiu.
- Correção mínima, no lugar da linha 1046. Com mais de uma cópia na base, a isenta da curta só vale se o diff toca exatamente uma e todas as que restam no head estão em linha não tocada; e a condição é curta se qualquer cópia dela na base for curta:

```
intactas = sum(c[0] == texto and not any(toca(c, h[1]) for h in hunks) for c in novas)
certa = de_velhas[texto] == 1 or copias[texto] == 1 and intactas == de_velhas[texto] - 1
incerta = not certa and any(curta(antes.encode("utf-8"), c[3], c[4]) for c in velhas if c[0] == texto)
```

- Correção conferida numa cópia descartável: S1, S2 e S3 passam a `apagada`, com violação na catraca; as sondas do A3 seguem fechadas; `tests/test_mutante_tres_casos.py` segue verde sem mudar nenhuma espera. O legítimo segue isento: a cópia única, a segunda que sai com a primeira intocada e a função da primeira renomeada. O resto da suíte não foi rodado com ela.
- Pede também um teste das três sondas e um mutante para cada parte da conta.
- Efeito a mais: duas cópias com a longa primeiro, que a base já aceitava, passam a `apagada`. É mais rígido, não afrouxa.

**Conferido e sem achado.** Função renomeada: só a isenta da que saiu vale. A isenta de outro arquivo é recusada antes da contagem (`bin/forge-mutante:908`, lido, não rodado). Corpo trocado entre duas condições de mesmo nome: a linha mostrada é a que saiu, e a ferramenta já não olha o corpo na base, onde a troca sem condição a menos também passa.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Lido: o delta de `874f360323b690cb1877b10fdd7db7c357fbf14e` ao head no domínio. Rodado no head: `tests/test_mutante_tres_casos.py`, 13 testes verdes; o resto é o do CI. Lacuna: `gitleaks` ausente do ambiente; o delta foi lido e não traz segredo.
