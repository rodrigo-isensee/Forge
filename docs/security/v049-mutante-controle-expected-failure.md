---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-controle-expected-failure
commit: 0de209bd8c4313a15e9570b2a25f949c07cfc952
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, PR 1894 (E1.4179), etapa E1.4214

- ci: 0de209bd8c4313a15e9570b2a25f949c07cfc952 verde

afrouxamento real: não. Todo controle que reprovava segue reprovando com saída 2; o diff troca o texto da linha e, num caso, reprova mais cedo.

## Gatilhos
Gatilhos: nenhum

O diff não toca `hooks/`, `docs/regras/`, `.github/`, `tests/catraca.py` nem `tests/config.json`; o parecer foi pedido pelo brief.

## Parecer
Aprovado, sem achados.

**Algum mutante passa a contar como morto ou a ser pulado sem reprovar?** Não. O controle marcado retorna com código 2 antes de aplicar a troca (`bin/forge-mutante:1652`), também no declarado equivalente. A rodada usa o pior código (`bin/forge-mutante:1776`), então a morte de outro mutante não o encobre. O resultado novo, `falha esperada`, não está entre os que `veredito` aceita como teste que rodou, nem entre os que matam (`bin/forge-mutante:400`).

**O código 2 reprova no CI?** Sim. O job de mutação do PR usa `pipefail` e sai com o código da ferramenta (`.github/workflows/ci.yml:879`), e o agregador exige esse job. O diário trata qualquer código diferente de 0 como falha (`.github/workflows/diario.yml:154`). A anotação do CI e o placar já reconhecem a classe `sem veredito`.

**Marcar o teste como `expectedFailure` vira escape?** Não por este diff. O teste declarado só com a marca reprova, sozinho ou ao lado de um que passa. Falha, erro ou declarado sem registro no controle continua `controle vermelho`: `marcados_de` devolve vazio (`bin/forge-mutante:382`). À parte, a catraca acusa a marca acrescentada a teste existente (`tests/catraca.py:568`).

**Limite que já existia:** numa classe declarada com um teste que passa e um marcado, o mutante que faz o marcado passar conta como morte. O diff não muda isso, e o corpo do PR o declara.

**Caso que ficou mais rígido:** a classe declarada só com teste pulado e teste marcado passava pelo controle e chegava a rodar o mutante; agora sai com 2 antes.

**A linha nova mostra algo indevido?** Não. Ela traz os nomes declarados na spec, cujo formato a validação já restringe: nome com quebra de linha ou com o separador da saída foi recusado na sonda.

## Achados

## Sondas

## Detalhe dos achados
Sem achados. Sonda própria, fora do repositório, chamando as funções da base e do head com registros montados: 8.856 combinações de testes declarados e resultados. Nenhuma passou de reprovada a aceita no controle, e nenhum veredito mudou. Das 1.556 que o controle aceitava, 232 agora saem com o aviso e código 2.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Executei os dois testes novos (OK). Os nove mutantes de `tests/mutantes/v049-mutante-expected.json` morreram no job de mutação do CI, conforme o registro dele; a suíte também é a do CI. Não verificado aqui: a comparação de ponta a ponta entre base e head, recusada duas vezes pela ferramenta por falta de CPU na máquina; a saída 2 de ponta a ponta está coberta pelo teste novo. Não rodei varredura de segredos; li o diff à mão e não há segredo.
