---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-piso-e-espera
commit: 80c2261e2fd261ce3a824571472ab7892bf485a2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, E1.4137 (PR 1840), revalidação

Aprovado. Os ajustes estão certos: o verde sem a proteção lida agora diz a dúvida na própria linha, e o teste que mudou de valor esperado prova mais do que antes.

Gatilhos: CI/CD (leitura do resultado dos checks exigidos; `bin/forge-vigiar-ci`).

afrouxamento real: não. Nenhum check deixou de ser exigido, nenhum código de saída mudou para o mesmo caso, salvo o do `mergeable` explicado abaixo, e nenhuma asserção saiu. O rótulo é pedido só porque a catraca vê um valor esperado trocado; a decisão é do dono (`R-DECISAO`).

- ci: 80c2261e2fd261ce3a824571472ab7892bf485a2 verde

## Achados
- A2 (recomendado) bin/forge-vigiar-ci:333 · não explorável: o GitHub barra o merge pela base nova. Os exigidos são lidos uma vez: se a base do PR muda durante a espera, o verde sai pela lista da base antiga. Correção: reler os exigidos quando `baseRefName` muda.
- A3 (recomendado) bin/forge-vigiar-ci:128 · não explorável: o GitHub barra o merge. Regra de ruleset que exige workflow (`workflows`) conta como regra sem exigido: com a proteção lida como inexistente, sai `fim=verde`. Correção: tratá-la como exigido desconhecido (`fim=incerto`).

## Sondas

## Delta lido
De e6e6d153 a 80c2261e, sem o que veio da develop: `bin/forge-vigiar-ci`, `skills/esperar-estado/envio-longo.md`, os testes, as specs de mutação e o fragmento. O merge da develop não traz edição à mão: a árvore dele é igual à do merge automático dos dois pais.

**A frase no verde (`bin/forge-vigiar-ci:358`).** Certa.
- Sai só com o verde já decidido e o PR mesclável; vermelho, conflito, espera e erro não passam por ela.
- Sem nenhum exigido conhecido, continua `fim=incerto` e 4. A guarda antiga não perdeu caso.
- O nome da base sai escapado, sem como forjar outra linha `fim=`.
- O código segue 0. Não achei script, hook nem workflow que compare a linha `fim=verde` ou leia o código de saída.
- O guia diz a frase, o que conferir e o código 4.

**A conta da lista parcial (`bin/forge-vigiar-ci:367`).** Agora só soma com exigido ausente. É a única mudança de resultado: um verde que esperava o `mergeable`, no meio de leituras parciais, podia sair `fim=incerto` cedo demais. Não reabre a espera sem fim: esse caso para na 10.ª leitura com `mergeable` desconhecido, e o total de 720 continua contando tudo.

**O teste que mudou de valor (`tests/test_vigiar_ci.py:359`).** Prova mais. A comparação segue exata, com o mesmo código 0, os mesmos dois casos (403 e 404) e o mesmo aviso em stderr; a linha esperada ficou mais específica. Rodei o teste novo contra a ferramenta antiga: falha nos dois casos, porque o verde seco não passa mais. O outro caso com valor trocado (`--exige` com a proteção não lida) falha do mesmo jeito. O teste renomeado manteve o corpo, e o nome antigo tinha ficado falso.

## Achados anteriores
- A1: corrigido na linha do verde e no guia.
- A2 e A3: abertos, não exploráveis, anteriores a este PR; o corpo do PR os declara fora.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI lido no commit revisado: suíte (10 partes), instalação e as quatro pernas de mutação verdes. Vermelhos, só `catraca` e o job que a alimenta, `catraca (conferência)`: o log traz uma recusa, a do valor esperado trocado no teste acima, que espera o rótulo. Pendente, só o status que espera os pareceres. Rodei aqui `tests/test_vigiar_ci.py` e `tests/test_vigiar_ci_manifesto.py`: 75 testes, todos verdes. Não rodei varredura de segredos; o delta, lido inteiro, não traz credencial.
