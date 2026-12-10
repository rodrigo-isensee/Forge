---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-medida-codigo-link
commit: 01921fe26f4574c75e2e405d86536a3d595da80a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1274, MEDIDA-DE-CODIGO-ESCAPA, E1.681 e E1.693)

Rodada 1 sobre `b190a739..14d47846` (4 commits: ataque, correção, mutantes, specs antigas).

- ci: 01921fe26f4574c75e2e405d86536a3d595da80a verde

## Revalidação (E1.693, volta 1)
Delta lido: `forge-check parecer delta` sobre `14d47846..01921fe2` (domínio: `bin/forge-check`, `tests/mutantes/v049-medida-codigo-link-2.json`, `tests/test_fechar_corte.py`, `tests/test_forge_tamanho.py`); nada fora dele foi relido.
- `SEM_IGNORAR_SUBMODULO` (`--ignore-submodules=none`) nas duas chamadas de `contagens_do_intervalo` (`--numstat` e `--raw`): vence o `ignore = all` do `.gitmodules` do próprio PR (A1 da segurança, S1).
- `test_gitlink_com_ignore_all_no_gitmodules_recusa`: `.gitmodules` com `ignore = all` e gitlink em `vendor/lib`; espera o gitlink marcado, 151 linhas e a recusa na abertura.
- `test_marca_com_gitlink_sai_com_a_linha_de_teto` (A1 do QA): a marca com gitlink sai com `teto: excedido, 151 linhas, marca de versão`; o HEAD vem do git do ambiente do teste.
- M11 (`modos=False` na medida da marca, `bin/forge-fechar:1883`) e M12 (sem a flag no `--raw`, `bin/forge-check:2767`): um mutante por linha de guarda mudada; o M11 cobre também a parte da marca do A3 da rodada 1.
- Verificadores nesta cópia, no head: `python3 -m unittest tests.test_forge_tamanho tests.test_fechar_corte`: 83 testes, OK; `bin/forge-mutante --processos 1` na spec -2: M9 a M12 morreram; `--cobertura --base 14d47846`: rc=0.
- CI do head (`gh pr checks 1274`): todos os concluídos verdes no 01921fe2 (suíte 10/10, instalação, catraca conferência, bateria passos e verificações longas, teto de pulados); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Rodada 1 (14d47846)

## O que foi lido
- `bin/forge_tamanho.py`: `com_modos` marca o link (120000 num dos lados) como `("-", "-")` e o gitlink (160000) como `("-", "gitlink")`; `conta` soma ao `e_codigo` o gitlink em qualquer pasta e todo arquivo de `bin/` e `scripts/` fora do `.md`; sem contagem vale `LINHAS_SEM_CONTAGEM` (151). A regra antiga segue dentro de `conta`: nada que contava deixa de contar.
- `bin/forge-check` `contagens_do_intervalo(..., modos=True)`: o `git diff --raw -z --no-renames` no mesmo `rev`; `--raw` que falha devolve None (falha fechada); `nomes_z` separa por NUL, cabeçalho e caminho alternados batem com o formato do `-z`.
- Os 6 pontos do H1 com `modos=True`: `cmd_pronto`, `tamanho_do_pr`, `tamanho_na_volta`, `tamanho_na_abertura` (`bin/forge-check`), `violacoes_do_tamanho` (`tests/catraca.py`), a medida da marca (`bin/forge-fechar`). Delta e escopo seguem sem os modos.
- Ampliação da E1.680 (seção no corpo do PR): o motivo confere (o `--numstat` não traz o modo; `forge_tamanho.py` é puro); o custo é um argumento por ponto.
- Tamanho: 53 linhas de código declaradas, dentro do teto do H1, um comportamento.

## Valores esperados trocados
Nenhuma asserção de teste existente mudou (os testes só ganham casos). Nas 5 specs antigas mudou só o texto `de`/`para` que acompanha a linha nova, com a mesma troca:
- `v0474-h1-ferramenta.json` M1 e M2, `v048-tamanho-numstat-binario.json` M1: `if not e_codigo(nome):` virou `if not conta(nome, menos, e_codigo):`.
- `v0474-h1-ferramenta-3.json` M20 e `v0481-corte-completo.json` M1: `estrito=True)` virou `estrito=True, modos=True)` (e `estrito=False, modos=True)` no `para` do M1).

## Verificadores (rodados nesta cópia, no head)
- `python3 -m unittest tests.test_forge_tamanho tests.test_catraca.TamanhoNoTextoDoPr tests.test_forge_pronto.CmdPronto.test_base_ausente_sai_2 tests.test_fechar_corte`: 90 testes, OK.
- `bin/forge-mutante --processos 1` nas duas specs novas: M1 a M10 morreram (M4, M6, M7, M8 por erro do teste: a asserção recebe None do mutante, morte válida).
- Specs antigas alinhadas: M20 (`v0474-h1-ferramenta-3`), M1 e M2 (`v0474-h1-ferramenta`), M1 (`v048-tamanho-numstat-binario`), M1 (`v0481-corte-completo`): todos morreram.
- `bin/forge-mutante --cobertura --base b190a739`: rc=0; `--conferir --base b190a739`: trechos no lugar.
- CI do head (`gh pr checks 1274`): todos os concluídos verdes no 14d47846 (suíte 10/10, instalação, catraca conferência, bateria passos e verificações longas); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Achados
- A1 (recomendado) bin/forge_tamanho.py:35 · Apagar um link de bin/ (:120000 000000 ... D) ou trocá-lo por arquivo comum vale 151 e pede a exceção do H1 (sonda: 151); só o lado novo 120000 traz código de fora. Falha fechada, mas atrito: cartão para medir só o modo novo.
- A2 (recomendado) bin/forge_tamanho.py:42 · Link com nome .md em bin/ (bin/t.md para docs/t.py) conta 0 (sonda: 0): o link em bin/ ou scripts/ poderia contar qualquer que seja o nome. Ameaça marginal (um invocador de uma linha já conta); cartão.
- A3 (recomendado) bin/forge-check:1565 · `modos=True` em tamanho_do_pr e tamanho_na_volta não tem teste que caia com `modos=False` (a medida da marca ganhou o M11 na volta 1). Cartão para um teste de link por ponto.
- A4 (recomendado) bin/forge-check:2756 · A flag no `--numstat` não tem mutante que morra: com `modos=True` o `--raw` já repõe o gitlink, e delta e escopo (sem os modos) não têm teste com `ignore = all`. Cartão para um teste do delta com o `.gitmodules` do PR.

## Parecer
Aprovado na volta 1 (01921fe2): o delta fecha o A1 da segurança e o A1 do QA com teste de comportamento e um mutante por linha; A4 é recomendação. Rodada 1:
Aprovado. A correção fecha as três fugas do I-146 (link, extensão estranha em `bin/` e `scripts/`, gitlink) com falha fechada no `--raw`, sem afrouxar o que já contava; testes de ataque caem na base e passam no head, 10 mutantes mortos, as 5 specs antigas só acompanham o texto da linha. A1 a A3 são recomendações (cartões nas ideias depois do merge), nenhuma devolve o item.
