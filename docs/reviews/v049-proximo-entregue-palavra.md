---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-proximo-entregue-palavra
commit: 3a4c060ee1fe6d133afeb5e146b0e36677faf479
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049-proximo-entregue-palavra (E1.887)

- ci: 3a4c060ee1fe6d133afeb5e146b0e36677faf479 verde
- detalhe: PR 1302 (rascunho), head 3a4c060e; `gh pr checks 1302`: suíte 1 a 10 de 10, bateria (passos, verificações longas, python 3.14, suíte verde), instalação, teto de pulados e catraca (conferência) em `pass`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, e `catraca` em `fail` pelo rótulo (arquivo de controle). Suíte não rerrodada aqui (R-REVIEW).

## O que foi revisado
Base-sha 8ab7c6e9..3a4c060e, 2 commits: `bin/forge-check` (`etapas_do_proximo`, 1 linha de lógica e 1 de conjunto, abaixo do teto H1), `tests/test_proximo.py` (classe `ProximoEntreguePelaRegra` e a fixture de `test_todas_entregues_nao_vira_pedido_sem_etapas`), a spec nova `tests/mutantes/v049-proximo-entregue-palavra.json`, o realinhamento em `tests/mutantes/v0432-integracao-2.json` e o fragmento `changelog.d/v049-proximo-entregue-palavra.md`.

## Conferência
- Faz o que a E1.879 pede: a etapa só sai `entregue` pela entrega conferida ou por `etapa_entregue_na_linha`, a mesma função que o arquivamento (`etapas_fechadas`) usa; `em curso` e `não verificável` não mudam. `etapas_fechadas` chama `etapas_do_proximo` com histórico vazio, então o arquivamento não muda com este diff.
- O `None` das linhas sem entrega entra no conjunto e não casa id de etapa: correto, e o comentário diz isso.
- A fixture de uma linha por etapa é o ajuste certo: a asserção não mudou, só a forma do histórico que a regra aceita.
- O realinhamento da spec de integração só troca o trecho `de`/`para` pela linha nova, mantendo a negação da mesma guarda; `forge-mutante --conferir --base 8ab7c6e9`: "conferidas: o trecho de cada spec do diff está no lugar". `--cobertura`: "coberta · bin/forge-check:9368 · ...v0432-integracao-2.json e ...v049-proximo-entregue-palavra.json · declarado, não provado". Uma guarda mudada, dois mutantes sobre ela, teste de comportamento (estado pela CLI), não de texto da fonte.
- Testes afetados: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_proximo` · Ran 38 tests · OK. A rodada do mutante da spec nova foi recusada pelo semáforo (load1/nproc acima de 0,75 na máquina); vale o "morto" do autor no PR e o CI.
- Commits em Conventional Commits, português, um comportamento cada.

## Dois ids na linha: aceitável, com custo medido
Medida no `## Histórico` real do v049 (`etapas_do_proximo` da base contra a do head, mesmo histórico): 42 de 98 etapas deixam de sair `entregue`. A maioria era falso positivo, o defeito que o cartão corrige ("Portões E1.829 ... acionados", "faltam review ... (E1.524 a E1.526)", "E1.540 a E1.542 devolvidas à fila", "observação: ... devolve passo E1.2"). Umas 7 eram entregas reais em forma que a regra não lê: o id de entrega não é o primeiro da linha ("...; E1.515 entregue (tech-lead ...)", também E1.300, E1.519, E1.840) ou há texto entre o id e a palavra ("E1.318 passada ... e entregue sem código", E1.253, E1.805). A forma "E1.1 e E1.2 entregues" não aparece no v049 (aparece em pedidos antigos).
É aceitável: o erro passa a ir para `não verificável`, que pede conferência, em vez de `entregue`, que esconde trabalho por fazer; e são as mesmas etapas que o arquivamento já não fecha, então `proximo` e arquivamento passam a concordar. A perda de leitura das entregas reais fica como recomendado (A1), para a regra comum das duas funções.

## Achados
- A1 (recomendado) bin/forge-check:9418 · etapa_entregue_na_linha só lê o 1.º id da linha: "...; E1.515 entregue", "E1.1 e E1.2 entregues" e "E1.318 ... e entregue" não fecham; no v049, ~7 entregas reais saem não verificável (E1.300, E1.515, E1.519, E1.840). Cartão: ler cada id seguido de entregue, e listas, na regra comum.

## Parecer
Aprovado. O conserto é mínimo e põe o `proximo` na mesma regra do arquivamento; os ataques 1, 2, 4, 6 e 7 passam no head (a queda na base é a do PR), e o 3 e a entrega conferida seguem fechando. A forma de dois ids que deixa de fechar não esconde entrega como `entregue`; o custo é mostrar como `não verificável` algumas entregas reais escritas fora da forma, já assim no arquivamento (A1, recomendado, cartão depois do merge). A entrada na develop espera a promoção da 0.49.2 e o rótulo da catraca (arquivo de controle).
