---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-volta-selada
commit: 7b748f753cf3ad9ffa3e0348e193e592b6b0f2c0
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (melhoria/v048-volta-selada, #1013, E14.379)

1.ª rodada no head 7b748f75, diff `2bf69586..7b748f75` (3 commits, 12 arquivos, +223 −14). Item E14.374 (BRIEF-VOLTA-CONTA-SEM-SELO).

CI do head vermelho: run 46263073196, job `suíte (python 3.12, parte 1/5)` falhou em `test_testes_tocados.MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check` (`['test_brief_volta_selada'] != []`, faltam no mapa FORGE_CHECK); sem linha de CI verde.

## O que o diff faz
- `bin/forge-check:4889` `selado()`: selado é o par (nome, sha256 do conteúdo) nas linhas `brief selado` do Histórico (`selos_do_pedido`); só o nome não basta.
- `bin/forge-check:4894` `voltas_da_branch(..., selos)`: só os briefs com nome selado e sha batendo contam como volta e como sucessor; o próprio segue fora.
- `bin/forge-check:4945` `gerar_volta`: o anterior não selado é recusado (rc 1, com `Corrigir:`), antes da contagem.
- `bin/forge-check:5120` `conferir_volta`: a contagem da R-QA e o `já tem volta` passam a ler os selados do pedido.
- `skills/briefs-e-conferencia/autor-ate-o-merge.md:11` e `changelog.d/v048-volta-selada.md`: o texto diz que as voltas contam os selados.

## Checklist (leitura)
1. Escopo: um comportamento (a volta parte de selado e conta selados), como pede o E14.374 ("na escolha do anterior e na numeração das voltas"). Código em `bin/forge-check`: +24 −10, dentro do H1.
2. R-QA preservada: na conferência, `real = max(n, n_anterior + 1, voltas + 1)` segue com `voltas` dos selados; um rascunho não selado não sobe nem baixa a contagem de um item selado. O `import io` removido não tem outro uso no arquivo.
3. Segurança do selo: o sha256 é do arquivo inteiro e o nome vem da regex `BRIEF_SELADO` (só `docs/briefs/<nome seguro>.md`); selo com outro sha não vale (testado nos dois papéis, anterior e volta contada).
4. Fixtures antigas: os 7 testes passam a selar o anterior no ponto de `gerar` (o helper `selar` calcula o sha no momento). Conferi as recusas `rc == 1` de `tests/test_volta_por_delta.py`: todas afirmam a mensagem específica, então a recusa nova "não é brief selado" não mascara outra recusa. `test_volta_conta_o_item_e_nao_a_cadeia` passa a selar a volta 2, que é a semântica nova (só selada é sucessora).
5. Guardas do diff: uma por linha, com mutante (M1, M2, M4, M5, M6 em `tests/mutantes/v048-volta-selada.json`; M19 realinhado em `tests/mutantes/v0480-g1-1-uma-volta-3.json`) e teste de comportamento do ramo de falha em `tests/test_brief_volta_selada.py`.
6. Commits: Conventional Commits em português, um por mudança coerente.

## Verificação
- `python3 -m unittest tests.test_brief_volta_selada`: 7 testes, OK.
- Classes tocadas (`test_volta_por_delta.BriefDeVolta`, `test_conferencia_base_dono.VoltaComABaseDoDono`, `test_erros_no_brief.LinhasDoDestinoNaVolta`, `test_estado_da_branch.Volta`, `test_etapa_do_brief.PqDoExecutor`, `test_forge.VoltaComRecomendacao`, `test_forge.BaseShaDoBrief`): 76 testes, OK.
- `bin/forge-mutante --processos 1 tests/mutantes/v048-volta-selada.json`: M1, M2, M4, M5, M6 morreram. `--ids M19` da spec `v0480-g1-1-uma-volta-3.json`: morreu.
- `bin/forge-mutante --cobertura --base 2bf69586`: todas as condições mudadas cobertas (4891, 4901, 4904, 4946).
- CI do PR #1013 no head: vermelho na parte 1/5 da suíte (acima), reproduzido local com `python3 -m unittest tests.test_testes_tocados.MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check` (FAILED, faltam no mapa FORGE_CHECK). As outras partes e as baterias passaram.

## Achados
- A1 (bloqueante) bin/forge-testes:160 · o módulo novo tests/test_brief_volta_selada.py usa o forge-check e não entrou no mapa FORGE_CHECK: CI vermelho no head (suíte parte 1/5, test_testes_tocados.MapaDoForgeCheck), reproduzido local. Incluir o módulo no mapa.
- A2 (recomendado) changelog.d/v048-volta-selada.md:2 · diz que o não selado "não serve de anterior, na geração e na conferência", mas `conferir_volta` (bin/forge-check:5104) aceita `Volta-de:` para brief não selado; a R-QA não cai (conta os selados), mas o texto promete mais. Ajustar o texto ou recusar também na conferência, em cartão.

## Sondas

## Parecer
Reprovado pelo A1: o CI do head está vermelho porque o teste novo não entrou no mapa `FORGE_CHECK` de `bin/forge-testes` (conserto de uma linha; o `bin/forge-testes --listar` e a seleção dos testes afetados dependem dele).

No mérito, a lógica faz o que o E14.374 pede: o `brief gerar --volta` recusa o anterior não selado, o rascunho nunca selado não entra na numeração nem no `já tem volta`, selo com sha diferente não serve de anterior, e as fixtures antigas seladas não escondem regressão (as recusas afirmam a mensagem).

O parecer de segurança no mesmo head (commit 7dd22f3f) reprova pelo A1 dele: o brief selado e depois editado sai da contagem das voltas (sonda S1), falha aberta da R-QA. Cito sem refazer e concordo com a correção mínima proposta lá (na contagem basta o nome selado; o sha só se exige do anterior), que inclui trocar a 2.ª metade de `test_selo_com_outro_sha_nao_vale` (tests/test_brief_volta_selada.py:64) e realinhar o M4. O A2 de lá coincide com o meu A2. A volta junta os bloqueantes num brief só; `bin/forge-check` é protegido: rótulo do time depois das revisões.
