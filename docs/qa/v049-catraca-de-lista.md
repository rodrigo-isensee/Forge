---
tipo: qa
contrato: 1
pedido: release-0.48.8
branch: melhoria/v049-catraca-de-lista
commit: 511ce53f3acebc3a650a312698bd42061319520f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: catraca de lista (PR 1181, E3.5)

- ci: 511ce53f3acebc3a650a312698bd42061319520f verde

Diff contra a develop: 4 arquivos, sem mudança em código de produção (`bin/`): a spec do vigia troca o mutante múltiplo (M6) por simples, a spec -3 ganha o M36, e dois testes de `tests/test_forge_vigia.py` apertam a guarda de rascunho. Sem `CA-n` novo; a obrigação é `R-QA` (mutante declarado por linha de guarda).

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| B3 rascunho na leitura não vira candidato | `Sozinho.test_b3_...rascunho...` (agora exige zero `head-mudou`, isto é, nem chega à releitura); M6 simples | rascunho na leitura | passou; M6 morreu |
| B3/D2 rascunho na releitura não escreve | `Corrida.test_d2_...` (3.º caso `isDraft: True`); M36 | rascunho na releitura | passou; M36 morreu |

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_forge_vigia`: saída 1, "nenhum teste prova a mudança" (35 testes `passa na base`). Esperado: o código de produção é idêntico na base, então o teste apertado passa nos dois lados; a prova de que o aperto morde está nos mutantes M6 e M36, que o teste agora mata (a antiga M6 múltipla escondia a guarda da releitura atrás da da leitura).

## Mutantes (36, uma spec por vez, carga abaixo de 8 conferida antes de cada)
- `v048-vigia-rascunho-3.json`: M30 a M36, todos `morreu` (M36 em `bin/forge-vigia:85`), rc=0.
- `v048-vigia-rascunho.json`: M1 a M16, todos `morreu` (M6 em `bin/forge-vigia:109`), rc=0.
- `v048-vigia-rascunho-2.json`: M17 a M29, todos `morreu`; M29 por `(erro)` do teste sob o mutante com o controle verde, que mata pela regra; rc=0.
- Sem sobrevivente, sem equivalente declarado.

## Cenários e resultado real
CI do PR 1181 no head 511ce53f: `gh pr checks` sem check pendente nem vermelho (suíte 1/10 a 10/10, pareceres, passos, python 3.14, instalação, teto de pulados, catraca, conferência; o resto `skipping` de push na develop). Suíte inteira não rodada à mão (ordem do dono).
