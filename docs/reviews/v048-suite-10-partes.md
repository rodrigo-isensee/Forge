---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-suite-10-partes
commit: c547c03a918f52a1750c411f243e61a8ed712078
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.981, PR 1085, 1ª rodada no head c547c03a)

Escopo: só o diff contra a develop (Base-sha 641b539e), commits f81ce978..c547c03a (E14.840, E14.948): `.github/workflows/ci.yml` (matrizes do PR e do push na develop de 5 para 10 partes, `--parte K/10`, `--somar-pulados 10`, reaproveitamento com `verdes = 11`), `scripts/ci-reaproveita.py` (regex das 10 partes), `bin/forge-check` (`JOBS_DO_AGREGADOR` em tupla literal), README, fragmento de changelog, specs de mutante antigas e testes.

- ci: c547c03a918f52a1750c411f243e61a8ed712078 verde

## Ferramentas (citadas, sem refazer)
- `gh pr checks 1085` no head c547c03a: suíte (python 3.12) partes 1/10 a 10/10, teto de pulados, bateria (passos), verificações longas, python 3.14, instalação, árvore já provada, pareceres e catraca (conferência) em `pass`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam parecer e rótulo; jobs do push na develop pulados por desenho.
- Mutantes declarados (`bin/forge-mutante tests/mutantes/v048-suite-10-partes.json`): M1 a M6 morreram (ci.yml:332, 378, 449, 295; ci-reaproveita.py:12; forge-check:11215). `--cobertura --base 641b539e`: rc 0; ci.yml sai `não coberto` por ser YAML (a ferramenta não o analisa), e as guardas dele mudadas estão em M1 a M4.
- Testes afetados (`python3 -m unittest tests.test_suite_partes tests.test_ci_workflow tests.test_forge_pronto.ProvaDoCi tests.test_ci_local`): 161 OK.

## Leitura
1. Check exigido não afrouxou. Os checks exigidos da develop (ruleset: `bateria`, `bateria (python 3.14)`, `catraca`) mantêm o nome. O agregador `bateria` segue com `needs: [bateria, pareceres, verificacoes, partes-doze, pulados-doze]`, `always()` e `success` exigido em cada um; o resultado da matriz `partes-doze` só é `success` com as 10 pernas verdes. O `rapida` da develop idem (`rapida-partes-doze` e o teto). O teto de pulados soma as 10 (`--somar-pulados 10`, falha fechada com parte faltando ou de outro N). O reaproveitamento exige 11 jobs verdes (10 partes e o teto), e o leitor só conta nomes `parte K/10` exatos: uma `parte 1/5` antiga não soma (teste). A conferência da entrega (`JOBS_DO_AGREGADOR`) lista as 10 partes e o teste a amarra aos needs do ci.yml.
2. Consumidores do nome da perna conferidos: `scripts/pesos-do-ci.py` (`PERNA` aceita N de dois dígitos), `scripts/suite-partes.py` (anotação `[0-9]{1,2}/[0-9]{1,2}`), `scripts/arvore-testada.py` (lê só o agregador de nome fixo). Nenhum quebra com 10.
3. R-CUSTO: repositório público e runners padrão (`ubuntu-26.04`), sem minuto cobrado; sem artefato, cache ou serviço novo (os artefatos de pulados passam de 5 para 10, de poucos bytes). O custo é de fila: 10 pernas no PR e 10 no push da develop contra o limite de jobs simultâneos da franquia; o desenho de pipeline é do devops, cito sem refazer.
4. A tupla literal em `bin/forge-check` tem o motivo comentado (custo do import pelos hooks), e o teste de igualdade com os needs impede divergência.
5. Tamanho (H1): código fora de testes e docs perto de 60 linhas, a maior parte troca de 5 por 10; um comportamento.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:83 · comentários ainda dizem "um quinto" e "5 pernas" (linhas 83, 84, 156, 182); o teste de sobra do 5 só olha `parte .../5)`. Trocar por "um décimo" e "10 pernas" no próximo toque.
- A2 (recomendado) docs/economia-de-tokens.md:10 · o texto segue dizendo que a bateria roda "em 5 partes paralelas"; o README foi atualizado e este não.
- A3 (recomendado) tests/test_suite_partes.py:600 · nomes de teste com "cinco" (linhas 314, 359, 600, 690) que agora conferem 10 partes; renomear ajuda quem lê a falha.
- A4 (recomendado) changelog.d/v048-suite-10-partes.md:2 · desequilíbrio previsto de 0,1% nos pesos; no run do head as partes foram de 2m50 a 5m23 (a maior uns 33% acima da média). Refazer tests/pesos-d4.json com scripts/pesos-do-ci.py após os primeiros runs da develop.

## Parecer
Aprovado. A mudança dobra as pernas sem afrouxar nenhum check exigido: os agregadores e a conferência da entrega exigem as 10 partes, e o reaproveitamento só conta os 11 jobs do N novo. Sem custo em dinheiro (R-CUSTO). Os quatro achados são de texto e de medida, recomendados, para cartão depois do merge.
