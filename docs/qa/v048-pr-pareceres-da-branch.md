---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-pr-pareceres-da-branch
commit: b171fa4e2e664cf7a4b730da78e83d3ff8bcef2b
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 pareceres da branch do PR (#978, classe C, E14.70, 1ª rodada)

O defeito em si está corrigido e provado: o caso do #974 (o head b43cd587 pelo sha, sem nenhuma ref) passa a escolher o item certo. Mas o head b171fa4e tem a bateria vermelha (suíte partes 1/5 e 2/5) por duas falhas que a mudança causa, ambas reproduzidas aqui e verdes na base adc1d8b0. Reprovado até corrigir.

- ci: não verde no `b171fa4e2e664cf7a4b730da78e83d3ff8bcef2b`: run 46185427575 com `suíte (python 3.12, parte 1/5)` e `parte 2/5` em falha (partes 3, 4, 5, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)` e `instalação` verdes); `catraca` e `catraca (conferência)` esperam parecer ou rótulo, fora da conta.

## Provas
- Vermelho antes do verde: `bin/forge-testes --vermelho adc1d8b0 --modulos test_pr_pareceres_da_branch` · `vermelho: base=adc1d8b0fb1b head=b171fa4e2e66`; revertidos à base `bin/forge-check` e o fragmento; 2 testes provam por asserção (`test_parecer_de_item_ja_mesclado_nao_trava_o_seguinte`, `test_parecer_da_propria_branch_desatualizado_ainda_reprova`) e 4 por API ausente (`branch_do_pr`/`branch_dos_pareceres`); `contagem: prova (API ausente)=4; prova (asserção)=2`. São 6 testes, não 7 como diz o texto do PR.
- Mutantes: `bin/forge-mutante` nas 3 specs (`v048-pr-pareceres-da-branch.json`, `-2`, `-3`), `rev=b171fa4e2e66`: M1 a M17 `morreu`, nenhum sobrevivente. M5 (linha 1745) e M12 (linha 1750) morrem por erro do teste sob o mutante, não por asserção. `--cobertura --base adc1d8b0`: as linhas 1744 a 1754 saem `coberta` (declarado, não provado); a rodada acima é a prova.
- Caso do #974 reproduzido numa cópia descartável: HEAD solto em b43cd587 (head do #974), apagadas as refs `origin/melhoria/v048-forge-patch-preparar` e `origin/pr/974`. `bin/forge-check pr v048 --previo --base origin/develop`: o forge-check da base (adc1d8b0) acusa `docs/reviews/v048-qa-testing-sob-demanda.md: commit: desatualizado: bin/forge-patch mudou depois do parecer` (e o QA e a segurança do mesmo item mesclado), o defeito; o do head b171fa4e deixa de citar o item mesclado e confere os pareceres de `v048-forge-patch-preparar` (só avisos de `suíte:`, da própria branch).
- Escopo: o diff de `bin/forge-check` troca duas linhas por `branch_do_pr` e acrescenta `branch_dos_pareceres`; o ramo novo só atua com a ref num sha sem nenhuma branch de trabalho; duas no sha, git que falha, base do fluxo, `branch:` ausente ou duplo seguem a regra de antes (`test_duas_branches_no_sha_ou_git_que_falha...`, `test_dois_valores_sem_branch_ou_base_do_fluxo...`). Nenhuma exigência foi afrouxada; ver A1 para a que mudou de resultado.
- Falhas reproduzidas no head (`python3 -m unittest`, verdes em adc1d8b0): `tests.test_meta85_revalida.RevalidaSoQuemBarrou.test_fora_da_branch_de_trabalho_revalida_pelo_diff_literal` e `tests.test_testes_tocados.MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check`.

## Achados
- A1 (bloqueante) bin/forge-check:1735 · `test_meta85_revalida` (linha 81) cai: HEAD solto sem ref, com `melhoria/x` existente, agora escolhe `melhoria/x` pelos pareceres e o `pr` acusa "sem o pedido de p1" em vez de "desatualizado". Verde na base; suíte parte 2/5.
- A2 (bloqueante) tests/test_testes_tocados.py:987 · o mapa `FORGE_CHECK` não lista o módulo novo `test_pr_pareceres_da_branch`, que usa o forge-check (esperado [], obtido ['test_pr_pareceres_da_branch']). Verde na base; suíte parte 1/5. Acrescentar o módulo ao mapa.
- A3 (recomendado) tests/mutantes/v048-pr-pareceres-da-branch.json:1745 · M5 e M12 (spec -2, linha 1750) morrem por erro do teste, não por asserção; a guarda só se prova pela exceção. Fazer o teste afirmar o valor retornado.
- A4 (recomendado) tests/test_pr_pareceres_da_branch.py:51 · o texto do PR e o brief falam em 7 testes vermelhos na base; são 6 (4 por API ausente, 2 por asserção). Corrigir o texto do PR.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Item já mesclado do mesmo pedido não trava o seguinte | `test_parecer_de_item_ja_mesclado_nao_trava_o_seguinte` + reprodução do #974 | sha sem ref | passou |
| Parecer desatualizado da própria branch segue reprovando | `test_parecer_da_propria_branch_desatualizado_ainda_reprova` | parecer da própria branch | passou |
| Ambiguidade falha fechada (duas branches no sha, git que falha) | `test_duas_branches_no_sha_ou_git_que_falha_seguem_a_regra_de_hoje` | duas refs, git falho | passou |
| `branch:` ausente, duplo, base do fluxo, outro pedido, fora das pastas de parecer | `test_branch_dos_pareceres_do_diff`, `test_dois_valores_...`, `test_arquivo_fora_das_pastas_...` | vazio, duplo, base | passou |
| HEAD solto sem ref segue como antes | `test_fora_da_branch_de_trabalho_revalida_pelo_diff_literal` (existente) | HEAD solto | falhou (A1) |
| Mapa de testes do forge-check completo | `test_mapa_lista_todo_modulo_que_usa_o_forge_check` (existente) | módulo novo | falhou (A2) |
