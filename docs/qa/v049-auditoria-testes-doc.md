---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-doc
commit: a5e46a5cdf7ab4070fcb556e7622253474c6db49
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 auditoria-testes-doc (PR 1415, E1.1619)

Classe T (só documento e fragmento). Sem `CA-n` de UX: as obrigações são as do brief selado (E1.1619) e do PR 1415. Sem gatilho de segurança, sem pedido de controle, sem teste novo: vermelho antes do verde e mutação não se aplicam (nada de código nem de teste mudou).

## CI
- ci: a5e46a5cdf7ab4070fcb556e7622253474c6db49 verde

`gh pr view 1415` deu `headRefOid` a5e46a5c (igual ao `Revisar-sha`), rascunho. `gh pr checks 1415`: suíte partes 1 a 10 (3.12), instalação, verificações longas, passos, pareceres, python 3.14, teto de pulados, `catraca (conferência)` e `árvore já provada` verdes; fora do exigido pelo parecer, só `bateria (espera parecer)` pendente (`bateria (pareceres)`, `bateria` e `catraca` esperam este parecer). Antes de começar: `forge-check parecer delta docs/qa/v049-auditoria-testes-doc.md` não achou parecer anterior (arquivo inexistente); parecer completo, não delta.

## Critério → teste → resultado
| Obrigação (brief E1.1619) | Teste / prova | Fronteira protegida | Resultado |
|---|---|---|---|
| `test_regra_so_na_fonte`, que caiu no 765dbf38, passa no head novo | `python3 -m unittest -v tests.test_forge.AntiDuplicacao tests.test_forge.Neutralidade`: `Ran 5 tests ... OK`; `test_regra_so_na_fonte ... ok` | cópia de texto de regra fora de `docs/regras/` | passou |
| O diff lista só o relatório e o fragmento | `git diff --name-only origin/develop...HEAD`: `changelog.d/v049-auditoria-testes-doc.md` e `docs/qa/auditoria-testes-2611.md`; nada em `tests/` | nenhum teste tirado nem mudado | passou |
| E1.1631 só troca a cópia do texto de R-DECISAO pela citação do ID | `git show a5e46a5c`: 1 linha, a célula do risco de T-2 (de frase copiada para "a obrigação de dizer o custo relativo ... `R-DECISAO`") | n/a | passou |
| Seção 4 lista cada recomendação com o que muda, o risco e o custo, sem remover nada | T-1 a T-10 e F-1, F-2: colunas recomendação (o que muda), defeito que deixaria de ser pego (risco), mutantes que citam e medida (custo em segundos); o texto diz "Nenhuma foi aplicada" e o diff não toca teste | remoção vai ao dono, uma por uma | passou |
| 3 medidas da seção 2 refeitas pelo comando do relatório | ver "Medidas refeitas" | n/a | 1 confere, 2 divergem (A1, A2) |
| AR-4 e AR-5 | AR-4 (teste herda o ambiente do CI) e AR-5 (`python` sem `-I` em caminho que decide): o diff não tem teste nem código; nenhum caso | n/a | não se aplica |
| Fragmento de changelog | `changelog.d/v049-auditoria-testes-doc.md`: uma entrada `### Adicionado`, diz "só documento, nenhum teste tirado nem mudado" | n/a | passou |

## Medidas refeitas (amostra de 3, com o comando da seção 9)
1. Specs e mutantes declarados ("8.269 mutantes em 1.164 specs", seção 3): `git archive 0ee707eee tests/mutantes`, soma de `len(mutantes)` com `python3 -I`: **1164 specs, 8269 mutantes**. Confere.
2. Peso da suíte ("261 módulos, 4.022 s", seção 2): `tests/pesos-d4.json` no commit 6edd59d2 (o de 26/11) e no 0ee707eee (a base da leitura): **309 módulos, soma 5.349 s** (306 e 5.318 s sem `evals.`). Não confere (A1). A conclusão de 29 s de texto (0,7% do total no relatório) fica em ~0,5% com o total real; não muda.
3. Runs do CI na janela 28/10 a 27/11 ("2.770 runs, 1.070 verdes", seção 2): `gh api repos/rodrigo-isensee/Forge/actions/workflows/ci.yml/runs?created=2026-10-28..2026-11-27&per_page=1`, `total_count`: **2.500**, com `status=success` **1.119**. Não confere (A2); pode ser a retenção de runs ou a borda da janela.

`não medido`: anotações de job por teste (a seção 1 já diz que o log não baixa neste ambiente), AST de 7.069 testes e percentuais de falha.

## Janela de carga
Sem E2E nem rodada longa: dois módulos unitários (14 s) e consultas ao `gh`. Não aplicável.

## Achados
- A1 (recomendado) docs/qa/auditoria-testes-2611.md:21 · A seção 2 diz "261 módulos, 4.022 s", mas o `tests/pesos-d4.json` do commit citado (26/11) e o da base lida dão 309 módulos e 5.349 s; corrigir os números ou dizer a fonte da contagem.
- A2 (recomendado) docs/qa/auditoria-testes-2611.md:16 · A seção 2 diz 2.770 runs e 1.070 verdes na janela 28/10 a 27/11; o `total_count` do mesmo `gh api` hoje dá 2.500 e 1.119 verdes; anotar a data da consulta e o fuso da janela.

## Cenários e resultado real
Documento coerente com o brief: nada é removido, cada remoção vai ao dono, as lacunas (20 dias sem nome de teste, cobertura, mutantes não rodados) estão declaradas e a seção 4 traz o risco e a medida de cada linha. Os dois achados são de exatidão de número e não mudam nenhuma recomendação; por isso aprovado, com os dois como recomendados para depois do merge.
