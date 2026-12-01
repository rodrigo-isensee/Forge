---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fixtures-libera-velhas
commit: bf0937f94ab661cced295082396a0f889bf27c9d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.837, PR 1067, revalidação da volta 2 no head bf0937f9)

## Revalidação (E14.837, head bf0937f9)
- delta lido: `forge-check parecer delta docs/reviews/v048-fixtures-libera-velhas.md`, intervalo e8efda30..bf0937f9; no domínio só `docs/engineering/v048-fixtures-libera-velhas.md`. Fora do domínio, conferi só a remoção de `docs/qa/fixtures-libera-velhas.md`, alvo do A4.
- ci: bf0937f94ab661cced295082396a0f889bf27c9d verde
- `gh run view 46533280672` (CI do bf0937f9, `completed success`): suíte 1/5 a 5/5, passos, python 3.14, verificações longas, instalação, teto de pulados e árvore já provada `success`; Catraca, Espera e Obsoletas do mesmo SHA `success`. O head do PR avançou para 5b4b7a88 só com pareceres de QA e segurança (docs/qa/, docs/security/).
- A4 resolvido: `docs/qa/fixtures-libera-velhas.md` foi apagado e o levantamento foi para a seção "Levantamento do QA (E14.313)" do documento de decisão, sem frontmatter de parecer; nenhum arquivo fora dos pareceres cita mais o caminho velho. `forge-check pr v048 --previo --base develop` no bf0937f9 não acusa mais pareceres divergentes (só "o último parecer não é aprovado", que é este). `forge-check docs --base develop`: `docs: ok`.
- O texto movido diz "Recomendação: cartão" nas duas tabelas, mas a 2ª marca "substituída pela decisão" e a introdução põe a decisão acima; não contradiz o PR.
- Teste do item: `python3 -m unittest tests.test_fixtures_libera_velhas` → `Ran 1 test ... OK`. Mutantes: nenhum; o delta não toca guarda.

## Revalidação anterior (E14.824, head e8efda30)

## Revalidação (E14.824, head e8efda30)
- delta lido: `forge-check parecer delta docs/reviews/v048-fixtures-libera-velhas.md`, intervalo 80190aee..e8efda30; no domínio só `tests/test_fixtures_libera_velhas.py` (docstring). Fora do domínio, li o diff de `docs/qa/fixtures-libera-velhas.md`, alvo do A1 e do A3.
- ci: e8efda30e90efb928afad01b0d1237423f7940a9 verde
- `gh pr checks 1067` no e8efda30: suíte 1/5 a 5/5, passos, python 3.14, verificações longas, instalação, teto de pulados, árvore já provada e catraca (conferência) `pass`; só `bateria (pareceres)` e `bateria` falham à espera dos pareceres.
- A1 resolvido: o levantamento ganhou frontmatter (`tipo: qa`, ADR 0004); `forge-check docs --base develop` no e8efda30: `docs: ok`.
- A2 resolvido: a docstring aponta `docs/engineering/v048-fixtures-libera-velhas.md`; `python3 -m unittest tests.test_fixtures_libera_velhas`: `Ran 1 test ... OK`.
- A3 resolvido: "Como se mantém" e "Provas" dizem que o trecho foi substituído pelo documento de decisão; a tabela `HOJE` e o arquivo de mutantes não aparecem mais como vigentes.
- Mutantes: nenhum; o delta não toca guarda.
- Mas a correção do A1 abre o A4: com `tipo: qa`, o levantamento passa a ser lido como um segundo parecer de QA do mesmo pedido e branch. `forge-check pr v048 --previo --base develop` (rc=1): `qa: pareceres divergentes do mesmo pedido e branch (docs/qa/fixtures-libera-velhas.md, docs/qa/v048-fixtures-libera-velhas.md); o portão mantém um arquivo só`. O frontmatter dele diz até `parecer: aprovado` no `commit: da669d7c`, head que o QA não aprovou.

## Achados resolvidos na volta 2 (bf0937f9)
- A4 (bloqueante) docs/qa/fixtures-libera-velhas.md:1 · o frontmatter `tipo: qa` faz do levantamento um 2º parecer de QA do pedido e branch; `forge-check pr --previo` recusa (pareceres divergentes, R-QA) e o merge fica barrado. Corrigir: levar o texto para docs/engineering/ (junto da decisão) ou apagá-lo, sem frontmatter de parecer.

## Sondas
- S1 · `forge-check pr v048 --previo --base develop` no e8efda30 + este parecer · espera: rc=0 · obtido: rc=1, `qa: pareceres divergentes do mesmo pedido e branch (docs/qa/fixtures-libera-velhas.md, docs/qa/v048-fixtures-libera-velhas.md)`

## 1ª rodada (E14.807, head 80190aee)

Escopo lido: `git diff ed37f103..80190aee` (Base-sha do brief): `bin/forge-testes`, `tests/test_fixtures_libera_velhas.py`, as 4 fixtures em `tests/hooks_velhas/mp1311-conformidade-destino/conformidade/`, `docs/engineering/v048-fixtures-libera-velhas.md`, `docs/qa/fixtures-libera-velhas.md` (levantamento do QA, E14.313), `changelog.d/v048-fixtures-libera-velhas.md`. Etapa de origem E14.800 (TRAVA-MODELO-FIXTURES e MP1311-FALSOS-POSITIVOS).

## Verificação
- ci: 80190aeee31b5eb144144b6e4eaf14c81dac133a verde
- `gh run list` da branch: o CI do 80190aee (run 46519196831) `completed success`, Catraca e Obsoletas `success`; no head atual 1e9aa681 (só pareceres de QA e segurança depois) a suíte 1/5 a 5/5 também passa e `bateria (pareceres)` falha à espera dos pareceres.
- `forge-check docs --base develop` no 80190aee e no 1e9aa681: `docs/qa/fixtures-libera-velhas.md: frontmatter: sem frontmatter no topo (ADR-0004)`, saída de erro (ver A1).
- Teste novo e o do mapa, rodados à mão: `python3 -m unittest tests.test_fixtures_libera_velhas tests.test_testes_tocados` → `Ran 212 tests ... OK (skipped=1)`.
- Sonda da justificativa da trava-modelo (a S1 do autor, refeita): as 5 fixtures apagadas, lidas de `b90fe5dbf^`, rodadas pela máquina de `tests/test_hooks.py` com `CLAUDE_PROJECT_DIR={tmp}/proj` (sessão fora do clone): as 5 liberam (`OK`, 5 de 5 verificadas). Controle, as mesmas 5 sem a troca: as 5 barram com `R-CONFORMIDADE: arquivo em vigor (.githooks/)` ou `(.forge/config.json)`. A recusa é a da raiz da sessão (HOOK-NAO-PROTEGE-RAIZ-DO-FORGE), de propósito; o caso legítimo já libera. Apagar está certo.
- Mutantes: nenhum a declarar. O diff em `bin/forge-testes` só soma o módulo a duas tuplas, sem linha de guarda; o `tests/mutantes/v048-fixtures-libera-velhas.json` saiu com as guardas das fixtures apagadas.
- Tamanho (H1): 2 linhas de código (`bin/forge-testes`); o resto é teste, fixture e documento.

## Os dois desvios declarados
1. **2 linhas em `bin/forge-testes`**: o módulo novo reaproveita `Hooks.executar_em_lote` sem herdar de `Hooks`, que é o critério do comentário E1.120 para `REAPROVEITAM_O_LOTE`; a entrada em `FORGE_CHECK` mantém `test_testes_tocados` verde (verde acima). Necessário e mínimo: fica.
2. **Decisão em `docs/engineering/`**: o brief pedia a faixa `docs/qa/fixtures-libera-velhas.md`, que é pasta de parecer do QA e o hook recusa ao tech-lead. O documento novo cita o levantamento e declara que substitui o "Como se mantém" de lá. Fica (a decisão técnica do Jarvis de 30/11 18:54 já o aceita), com o A3 para o texto velho.

## Conferência do pedido
- Ordem do dono (29/11 07:24): testar as fixtures contra a develop antes de apagar as branches. Feito; as 4 que liberam ficam como regressão, o que não contraria a ordem: a branch antiga pode sair sem perder caso.
- Trava que lê grafia não ganha volta: as 6 do mp1311 que barram saem e a linha MP1311-GRAFIA-TMPDIR-PROVA está em `docs/kanban/ideias.md` da pasta de controle (linha 155).
- O teste afirma o mínimo (`minimo(..., len(nomes))`) e a lista exata da pasta, e exige `esperado == {"codigo": 0}` de cada fixture; executa todas (`executar_em_lote == len`). Checklist 11 coberto.

## Achados da 1ª rodada (resolvidos no e8efda30)
- A1 (bloqueante) docs/qa/fixtures-libera-velhas.md:1 · levantamento novo sem frontmatter: `forge-check docs --base develop` falha no 80190aee, "sem frontmatter no topo" (ADR 0004, R-REVIEW); é o A1 do QA. Corrigir: frontmatter válido ou mover o texto para fora de docs/qa/.
- A2 (recomendado) tests/test_fixtures_libera_velhas.py:4 · a docstring diz que a decisão por fixture está em docs/qa/fixtures-libera-velhas.md; ela está em docs/engineering/v048-fixtures-libera-velhas.md (R-REVIEW, legibilidade). Troque o caminho.
- A3 (recomendado) docs/qa/fixtures-libera-velhas.md:40 · "Como se mantém" e "Provas" (l. 45-49) descrevem a tabela HOJE e o arquivo de mutantes que o PR apagou, e as recomendações dizem "cartão"; o QA marca o trecho como substituído pelo documento de decisão (R-REVIEW).

## Parecer
Aprovado no bf0937f9: o A4 está resolvido (levantamento em docs/engineering/, sem frontmatter de parecer), o CI do head é verde e o código não mudou desde a 1ª rodada.

No e8efda30: reprovado pelo A4. A1, A2 e A3 estão resolvidos pela volta 1 (E14.818) e o CI do head é verde fora dos portões de parecer, mas o frontmatter que resolveu o A1 faz o levantamento contar como parecer de QA e o `forge-check pr` barra o merge. O código não muda; na volta, leio só o delta.

Na 1ª rodada: reprovado pelo A1. O código está certo e faz o que a E14.800 pede: decisão por fixture registrada, as obsoletas saem com a justificativa provada (sonda refeita com controle), as legítimas ficam com teste que falha se voltarem a barrar. Mas o documento novo em docs/qa/ quebra o `forge-check docs`, pré-voo do PR. O A2 e o A3 são de texto; cabem na mesma correção (o A3 é o A2 do QA). Na volta, leio só o delta.
