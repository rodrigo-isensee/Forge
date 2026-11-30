---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fixtures-libera-velhas
commit: 80190aeee31b5eb144144b6e4eaf14c81dac133a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 fixtures libera velhas (E14.808, PR 1067)

- ci: 80190aeee31b5eb144144b6e4eaf14c81dac133a verde
- `gh pr checks 1067` no head: suíte partes 1 a 5, instalação, verificações longas, pareceres, passos, teto de pulados, `catraca` e `catraca (conferência)` concluídos e verdes; só `bateria (espera parecer)` pendente, que espera este parecer.
- Clone próprio de revisão, no head. O diff do PR não muda guarda (`bin/forge-testes` só soma o módulo às listas), então não há mutante declarado.

## Achados
- A1 (recomendado) docs/qa/fixtures-libera-velhas.md:40 · "Como se mantém" e "Provas" (tabela HOJE, mutantes M1-M4) descrevem o teste e o JSON de mutantes que o PR apagou; o doc de decisão a declara substituída, mas o levantamento do QA segue com texto falso. Alinhar depois do merge (R-DOCS).
- A2 (recomendado) tests/test_fixtures_libera_velhas.py:4 · o docstring manda para docs/qa/fixtures-libera-velhas.md pela decisão por fixture; ela está em docs/engineering/v048-fixtures-libera-velhas.md.

## Sobre a seção "Como se mantém" do QA (pergunta do brief)
Não é bloqueante. É texto desatualizado em doc de levantamento, sem efeito no comportamento nem em requisito: o doc de decisão (`docs/engineering/`) diz de forma explícita que a seção de lá fica substituída pela dele. Vira cartão (A1) para o QA alinhar o levantamento depois do merge.

## Critério → teste → resultado
Sem UX; critérios do pedido (E14.800): só as 4 legítimas ficam e liberam; as obsoletas saem; o módulo entra nas listas do `forge-testes`.
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| as 4 fixtures legítimas liberam (rc 0, stderr vazio) | `test_mp1311_conformidade_destino_libera_as_legitimas` | fixture que voltar a barrar | passou (OK, 1 teste) |
| só as legítimas ficam na pasta | mesmo teste (lista exata) | fixture a mais na pasta | passou; com `extra-libera.json` copiada para a pasta, o teste cai (lista difere) |
| guarda contra pasta vazia | `minimo(..., 4, branch)` no mesmo teste | pasta renomeada ou esvaziada | passou |
| módulo roda no filtro dirigido | `test_testes_tocados` (CI, partes da suíte verdes) | módulo fora de `FORGE_CHECK` | passou no CI |

## Provas
- Vermelho (`bin/forge-testes --vermelho ed37f103e228d79a6f267921e9e665acf469b72d --modulos test_fixtures_libera_velhas`): `vermelho: base=ed37f103e228 head=80190aeee31b módulos=test_fixtures_libera_velhas` · `H=ok · B=falha · prova (asserção)` · `contagem: prova (asserção)=1`.
- Mutação à mão no diff: fixture extra na pasta faz o teste falhar (`Lists differ ... 'extra-libera'`); removida em seguida, árvore limpa.
- Local: `bin/forge-testes tests/test_fixtures_libera_velhas.py` · `Ran 1 tests ... OK`.
