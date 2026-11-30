---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fixtures-libera-velhas
commit: 80190aeee31b5eb144144b6e4eaf14c81dac133a
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.807, PR 1067, 1ª rodada no head 80190aee)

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

## Achados
- A1 (bloqueante) docs/qa/fixtures-libera-velhas.md:1 · o PR adiciona o levantamento sem frontmatter; `forge-check docs --base develop` sai com erro "sem frontmatter no topo (ADR-0004)" no 80190aee (ADR 0004, R-REVIEW). Defeito provado, o mesmo do A1 do QA. Corrigir: frontmatter válido ou mover o texto para fora de docs/qa/ (o hook barra o tech-lead em docs/qa/).
- A2 (recomendado) tests/test_fixtures_libera_velhas.py:4 · a docstring diz que a decisão por fixture está em docs/qa/fixtures-libera-velhas.md; ela está em docs/engineering/v048-fixtures-libera-velhas.md (R-REVIEW, legibilidade). Troque o caminho.
- A3 (recomendado) docs/qa/fixtures-libera-velhas.md:40 · "Como se mantém" e "Provas" (l. 45-49) descrevem a tabela HOJE e o arquivo de mutantes que o PR apagou, e as recomendações dizem "cartão"; o QA marca o trecho como substituído pelo documento de decisão (R-REVIEW).

## Parecer
Reprovado pelo A1. O código está certo e faz o que a E14.800 pede: decisão por fixture registrada, as obsoletas saem com a justificativa provada (sonda refeita com controle), as legítimas ficam com teste que falha se voltarem a barrar. Mas o documento novo em docs/qa/ quebra o `forge-check docs`, pré-voo do PR. O A2 e o A3 são de texto; cabem na mesma correção (o A3 é o A2 do QA). Na volta, leio só o delta.
