---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-plano-fixtures
commit: 746243db5141a775040af96e266b23c48663dadc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052 (a fixture mudada leva ao plano o teste que a lê, E900.1542, PR 2063)

## Rodada anterior: reprovado no head `c48b70c061e437ce03efe214afa463fe4bc665af`
Reprovado pelo mesmo defeito do A1 da segurança. A leitura pelas expressões do teste ficava como estava; o conserto recomendado era um só, de duas linhas mudadas, pelo caminho que o `COBRE` já usa no `main`.

1. **A1, bloqueante,** `bin/forge-testes:2043`: o plano sem os opcionais só era montado se alguém declarasse `COBRE`, e mesmo ele somava os leitores da fixture (linha 969). O plano que cabia no limite era cortado e perdia testes que a base rodava.
2. **A2, recomendado,** `bin/forge-testes:2049`: com o A1 corrigido, o aviso "o plano sem o COBRE" devia dizer também "e sem os leitores da fixture".
3. **A3, recomendado,** `bin/forge-testes:1135`: a leitura de todos os testes rodava de novo no corte (7,9 s no plano só com a fixture, 14,3 s no cortado).

Sonda S1 daquela rodada: `bin/forge-testes --afetados --listar -- bin/forge-vigiar-ci tests/hooks/parecer/api-leitura-libera.json` devia trazer os 9 módulos da base (932 testes) e saía cortado, sem 6 deles.

### O conserto recomendado
1. Em `planejar_afetados`, ler as fixtures só com `cobre is None`, acima da linha que reatribui `cobre`.
2. No `main`, `declaram` passa a valer também se algum caminho é fixture.

Simulado em memória, com a mesma fixture de `tests/hooks/parecer/`:

| Junto da fixture | Base | Head daquela rodada | Com o conserto |
|---|---|---|---|
| fragmento de changelog | 900 testes | 511, perde 3 módulos | 995, não perde, ganha 9 |
| `.github/workflows/obsoletas.yml` | 709 | 409, perde 5 | 999, não perde, ganha 3 |
| `bin/forge-vigiar-ci` (tem `COBRE`) | 932 | 537, perde 6 | 1031, não perde, ganha 9 |

Pedia também dois testes pelo `main` (com e sem `COBRE`), um mutante para cada condição e, na mesma volta, o A2 e o A3 da segurança.

### O que foi conferido naquela rodada
- **Forma:** a mais simples entre as que resolvem sem lista à mão. O `COBRE` só aceita arquivo exato; aceitar pasta exigiria ao menos 18 módulos a declarar, e o teste que esquecesse a declaração sairia do plano em silêncio.
- **PR comum tem o mesmo plano:** sem fixture no diff, `leitores_das_fixtures` volta vazio antes de ler os testes, e há teste disso. A amostra de 40 PRs do corpo não foi refeita.
- **Fixture sem leitor:** segue com o aviso, e os 8 arquivos contados no corpo conferem com a leitura das 3872 fixtures da árvore.
- **Plano do diff sem opção:** segue na suíte completa.
- **Testes e CI daquele head:** 12 testes verdes na cópia e CI verde, mutação inclusa.
- **Afrouxamento naquele head:** só no plano local, pelo A1.

## Segunda rodada: reprovado no head `af1342f67d520701a45f8fb521d681b2c7163aaf`
Delta lido: de `c48b70c061e437ce03efe214afa463fe4bc665af` a `af1342f67d520701a45f8fb521d681b2c7163aaf`, pelo `forge-check parecer delta`.

O conserto do plano está certo e fecha os três achados. Reprovado por um defeito novo, no teste: um mutante que morria passou a sobreviver, e o CI do head está vermelho por isso.

- **A1 fechado.** As duas mudanças entraram como recomendadas, com teste pelo `main` (com e sem `COBRE`) e um mutante para cada. Refiz a comparação de quatro casos, base contra este head, com uma fixture de `tests/hooks/parecer/`: fragmento 900 e 995, `bin/forge-pesado` 875 e 966, `bin/forge-vigiar-ci` 932 e 1031, `obsoletas.yml` 709 e 999. Nenhum perde módulo. A varredura de 218 arquivos do autor não foi refeita.
- **A2 fechado.** O aviso diz "o plano sem o COBRE e sem os leitores da fixture".
- **A3 fechado.** A leitura fica guardada pelo conteúdo dos testes, com teste de que o corte não lê de novo e de que o teste mudado é relido. Os 8,4 s são medida do autor; na minha, o processo já tinha a leitura guardada, e por isso ela não os confere.

### O 1031 é aceitável
O limite continua 1000 e o PR não mexe nele. Os módulos escolhidos somam 992. Os outros 39 são o `test_ambiente_git`, que o corte acrescenta fora do limite sempre que o diff toca um script que chama git, regra que já existia na base. Na base este caso não passava pelo corte (932, inteiro), e por isso os 39 não apareciam; agora os leitores da fixture levam ao corte. Esse excesso é fixo e não cresce com o número de leitores.

### O limite que o autor declarou sem executar
Executei num repositório de brinquedo. É anterior em parte e novo em parte:
- **O mecanismo é anterior:** sem fixture, quando o `COBRE` leva o plano ao corte, a base já tira quem importa o teste que declara o hook.
- **O gatilho pela fixture é novo:** um plano que cabia na base perde esse módulo quando os leitores da fixture passam do limite.

Na árvore de hoje ninguém cai nele. Dos 23 hooks, 7 são declarados em `COBRE`; em nenhum há módulo que entre só por importar quem declara, e os planos deles têm mais de 7 mil testes, já cortados na base. Por isso é recomendado, não bloqueante.

### O conserto do A4
Uma linha no fim de `test_modulos_que_se_importam_nao_travam_o_plano`, sem mudar o script:

`self.assertFalse(self.leem("import test_y\n", test_y="import test_x\n"))`

O `except RecursionError` novo transforma o laço em "na dúvida, o módulo entra", e o teste só afirmava que o módulo entra. Com a linha, o par que se importa e não lê a fixture tem de ficar fora: passa no código de hoje e reprova com o M25 (executei os dois).

### Achados daquela rodada
- A4 (bloqueante) bin/forge-testes:878 · o `except RecursionError` novo engole o laço de importação: o M25 (guarda da linha 834) morria no head anterior e sobrevive neste. A mutação da spec 2 e a `bateria` estão vermelhas no CI. Conserta-se no teste, tests/test_testes_plano_fixtures.py linha 89
- A5 (recomendado) bin/forge-testes:1142 · o corte repõe quem declara o hook em `COBRE`, não quem importa esse teste: com fixture no diff, um plano que cabia pode perder o importador. Sem caso na árvore de hoje. Corrija no corpo do PR o "não executado" e leve a cartão

### Sonda daquela rodada
- S2 · M25 em pasta descartável, test_modulos_que_se_importam_nao_travam_o_plano, em c48b70c06 e em af1342f67 · espera: reprova nos dois · obtido: reprova em c48b70c06 (errors=1), passa em af1342f67 (OK)

### Conferido naquela rodada
- **CI do head, lido às 21:59:** concluído e vermelho em `mutação (specs do diff)` da `v052-testes-plano-fixtures-2.json` e em `bateria`. A anotação do check nomeia o M25. Verdes: as dez partes da suíte, as outras cinco specs do diff, a instalação e a catraca. O log completo não foi lido (rede do sandbox); a causa vem da anotação e da sonda S2.
- **Os outros 14 mutantes da spec 2** reprovam nos dois heads, na mesma sonda.
- **Brinquedo do A5:** hook em `COBRE` (300 testes), importador (200) e fixture com dois leitores de 300: na base o importador fica, neste head sai.
- **Testes:** `tests.test_testes_plano_fixtures` e `tests.test_mapa_calculado`, 36 verdes na minha cópia.

Afrouxamento naquela rodada: não. O diff não toca workflow, hook nem catraca, e nenhum plano local medido na árvore real perde módulo. O A4 é perda de prova de uma guarda que continua no código.

Veredito daquela rodada: **reprovado** pelo A4, que se fecha com uma linha no teste. O A5 não devolve sozinho.

## Revalidação no head `746243db5141a775040af96e266b23c48663dadc`
Delta lido: de `af1342f67d520701a45f8fb521d681b2c7163aaf` a `746243db5141a775040af96e266b23c48663dadc`, pelo `forge-check parecer delta`. É uma linha em `tests/test_testes_plano_fixtures.py`; `bin/forge-testes` não mudou.

- **A4 fechado.** A linha é a recomendada: o par que se importa e não lê a fixture tem de ficar fora do plano. Sem a guarda da linha 834, o laço acaba em `RecursionError`, o módulo entra e a afirmação reprova. O check de mutação da spec `v052-testes-plano-fixtures-2.json`, que tem o M25 e estava vermelho por ele, passou neste head.
- **A5 segue recomendado.** O corpo do PR já traz o caso como executado, com o mecanismo anterior e o gatilho novo; falta o cartão.
- **Defeito novo:** nenhum. A afirmação que o teste já tinha ficou, e a nova só acrescenta prova.

### Conferido nesta rodada
- **Teste tocado:** `tests.test_testes_plano_fixtures`, 16 verdes na minha cópia.
- **M25 na minha máquina:** não executado neste head, porque o `forge-mutante` recusou por CPU acima do teto. A prova é o check do CI no mesmo sha.
- **CI do head, lido às 22:22:** concluído. Verdes as dez partes da suíte, as seis specs de mutação do diff, a instalação, a catraca e as demais conferências; pendente só `bateria (espera parecer)`.

- ci: 746243db5141a775040af96e266b23c48663dadc verde

## Achados
- A5 (recomendado) bin/forge-testes:1142 · o corte repõe quem declara o hook em `COBRE`, não quem importa esse teste: com fixture no diff, um plano que cabia pode perder o importador. Sem caso na árvore de hoje. O corpo do PR já o descreve; falta levar a cartão

## Parecer
afrouxamento real: não. O delta só acrescenta uma afirmação a um teste; nenhum workflow, hook, catraca ou guarda muda.

**Aprovado.** O único bloqueante da rodada anterior está fechado e provado no CI deste head. O A5 não devolve e vira cartão depois do merge.
