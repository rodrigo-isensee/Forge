---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-hookspath-so-leitura
commit: 84af23983e2d924af112514208cf8e968121cd09
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (E14.1319, PR 1129, revalidação da volta 2 no head 84af2398)

Escopo lido (H3): só o delta de `forge-check parecer delta docs/reviews/v048-hookspath-so-leitura.md`, intervalo `d40d89d2..84af2398`, no domínio: `hooks/conformidade.py`, `tests/mutantes/v048-hookspath-so-leitura.json`, `tests/test_hookspath_so_leitura.py`. A rodada anterior (head d40d89d2) reprovou pelo A2 do review (mutante da linha do pulo do `-f`); a segurança trouxe o A2 dela (parada na 1.ª não opção e na `--`).

## Verificação
- ci: 84af23983e2d924af112514208cf8e968121cd09 verde
- Fonte do CI: `gh pr checks 1129` com o head 84af2398 · todos `pass` (suíte 1/10 a 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, árvore já provada, catraca (conferência)).
- Teste do diff, à mão: `python3 -m unittest tests.test_hookspath_so_leitura` · 11 testes, OK.
- Mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v048-hookspath-so-leitura.json` · M1 a M11 morreram (linhas 1600, 1602, 1605, 1606, 1607, 1608, 1609, 3157, 3159).
- Cobertura das guardas: `bin/forge-mutante --cobertura --base origin/develop` · todas as linhas de guarda `coberta`, nenhuma `sem mutante`.

## Leitura do delta (checklist)
1. A2 do review corrigido: M8 (`if nome_do_arquivo:` para `if False:`) declarado e morre.
2. A2 da segurança corrigido: `config_so_le` para na 1.ª não opção e na `--` (hooks/conformidade.py:1602); palavra com `-` depois delas recusa (linha 1608). O `git config` para de ler opções na 1.ª não opção, o que a sonda S5 prova em teste no git real. Das opções permitidas, só `-f`/`--file` levam valor, e o pulo já as cobre; nenhuma outra engole a ação.
3. Recusas: `<chave> <valor> --get|-l|--list|--get-all`, com `--global` e com `--` antes; o controle `--get -- core.hooksPath` passa. O ramo da linha 1608 com leitura antes (`--get core.hooksPath --unset`) segue recusado e mata o M9.
4. Mutantes: M2, M3 e M6 realinhados ao texto novo; M9 a M11, um por guarda nova.
9. Commit `fix(hooks)` único e coerente; a função cresce 6 linhas, dentro do teto.

## Parecer
Aprovado. O A2 do review e o A2 da segurança estão corrigidos com teste do ramo de falha, os mutantes M1 a M11 morrem e a cobertura não aponta guarda sem mutante; CI verde no head.
