---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-hook-prazo-clone-recem
commit: acaf095ae55ccc504894678fc81ad69fab04b40c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (HOOK-PRAZO-3S-CLONE-RECEM; E1.1262, PR 1378)

- ci: acaf095ae55ccc504894678fc81ad69fab04b40c verde

## Escopo lido
Diff `96a99532..acaf095a` (2 commits): `hooks/_comum.py` (o `teto_do_prazo`, o `ao_vencer` do `vigia_de_prazo` e o tratador `vencer` do `executar`), `tests/test_pr_hook_prazo.py` (`RelogioDoSinal` e os 7 testes de `PrazoDoGitFrio`), `tests/mutantes/v049-hook-prazo-clone-recem.json` (8 mutantes), `tests/mutantes/v0481-prazo-forge-3.json` (M19 realinhado), `tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md` (medida do corpus) e o fragmento `changelog.d/v049-hook-prazo-clone-recem.md`. Classe N. Código: 28 linhas acrescentadas e 5 tiradas em `hooks/_comum.py`, contando docstrings e comentário; um comportamento (rearme único por trabalho dos filhos), dentro do teto (H1).

## Verificações
- **O teto não sobe.** `teto_do_prazo()` devolve `max(PRAZO_DA_DECISAO_S, PRAZO_DO_MERGE_S)`, o mesmo teto de `prazo_da_decisao` (7,5 s com as constantes de hoje). O `vencer` só rearma com `hook.prazo_s < teto` e grava `hook.prazo_s = teto`, então rearma uma vez só. O rearme conta de `inicio` (a partida do processo, com a idade), nunca de `partida`. Com `prazo_do_hook` acima do teto, ou depois do `estender_prazo` (merge) ou da carga no teto, não rearma. O `test_ataque_o_teto_nao_some` confere a sequência do vigia nos quatro casos, inclusive `[1.0, 4.5, 0, ...]` com idade de 2 s.
- **Fail-closed.** Sem rearme, o tratador lança `PrazoVencido`, e o segundo vencimento recusa no teto com "não decidiu em 7.5 s". O `resta()` passa a valer teto + 2 x 0,5 s = 8,5 s, dentro do `timeout` de 10 s (o mesmo caminho do merge, `test_ataque_teto_cabe_no_timeout_do_hooks_json_com_folga` sem mudança).
- **Só a CPU do kernel alonga.** O dado vem de `os.times()[2:4]` (filhos: user e system), medido como diferença desde a partida do `executar`. Marca na pasta, mtime, variável de ambiente, a CPU do próprio hook e a CPU anterior ao `executar` (driver do lote) recusam em 3 s, cada caso com o seu teste. O handler que volta normalmente retoma a espera do `subprocess` (PEP 475), então o `git` em curso não é interrompido.
- **Arquivos fora da lista original.** `tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md` só levam a medida do corpus a 7175047: 553 x 3 = 1659 passos, +0,348% sobre 7150166, dentro da alçada de +0,5% dos hooks, com subprocessos iguais (6816). A `suíte (python 3.12, parte 3/10)` verde no head confirma a conta. `tests/mutantes/v0481-prazo-forge-3.json` só realinha `de`/`para` do M19 à linha nova do `with` (AR-12 evitado). Nenhuma outra spec cita as linhas mudadas (grep em `tests/mutantes/`). `forge-mutante --conferir --base 96a99532`: "o trecho de cada spec do diff está no lugar".
- **Mutantes.** Há um por linha de guarda (M1 a M8), e `--cobertura --base 96a99532` dá a linha 3087 coberta por M1, M2, M3 e M7. `bin/forge-mutante --processos 1` foi recusado pela carga ("load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado"; load de 8 a 13 em 4 núcleos durante 2,5 min). Por isso apliquei à mão na minha cópia os três da recusa: M5 (raise vira return) dá 3 falhas, M1 (sem o teto) dá 6 e M3 (sem a metade da parede) dá 2. Todos morrem. Restaurei o arquivo com `git checkout`. Para M2, M4 e M6 a M8 fica a medida do autor no PR (8 de 8 mortos).
- **Teste do item.** `python3 -m unittest tests.test_pr_hook_prazo.PrazoDoGitFrio tests.test_hooks.SondaS1ComRelogioFalso.test_prazo_conta_da_partida_do_processo` no head: 8 testes, OK (0,37 s). Os testes usam relógio falso, sem sono real nem hora atual.
- **Afrouxa regra.** Afrouxa o prazo, não a decisão: a checagem roda inteira e nada é liberado por vencimento. O título traz a marca `[afrouxa-regra: ...]`, e o rótulo do dono vem depois dos pareceres. Nada sai de `docs/regras/` nem de `tests/config.json`. O PR tem critério de reversão e diz o que não foi verificado (CPU somada na linha do E1.449).
- **CI:** o run 48463405070 no head acaf095a terminou `success`. Todos os checks estão concluídos e verdes (suíte 1/10 a 10/10, instalação, verificações longas, catraca de conferência), fora `bateria (espera parecer)` e `catraca (espera rótulo)`.
- **Commits:** dois, em Conventional Commits em português. O segundo só move o tratador para dentro do `executar`, por custo.

## Achados
- A1 (recomendado) hooks/_comum.py:3087 · `os.times` conta só os filhos já colhidos. Um `git` longo único, ainda em curso aos 3 s (o 1.º `status` da cópia fria), segue recusando em 3 s, e o rearme cobre só a série de `git` curtos. A medida `proprio=`/`filhos=` que o PR promete deve dizer qual dos dois casos ocorre.

## Parecer
Aprovado. O vigia da decisão ganha um rearme único até `max(PRAZO_DA_DECISAO_S, PRAZO_DO_MERGE_S)` quando a CPU dos filhos medida pelo kernel chega à metade da parede. O teto não sobe, o vencimento sem rearme recusa e nenhum dado forjável alonga o prazo, e os testes provam cada um desses pontos com três mutantes conferidos à mão. O custo do corpus fica na alçada. A1 é recomendado e vira cartão depois do merge.
