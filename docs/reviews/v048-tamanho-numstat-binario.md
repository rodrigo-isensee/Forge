---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-tamanho-numstat-binario
commit: 5d076f3340b16c8cd884a29c395e97a9ef4e2ce8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1155, PR 1113, binário e -diff no numstat)

Diff lido: `223f4d83..5d076f33` (2 commits, 5 arquivos; código só `bin/forge_tamanho.py`, +8/-3).

- ci: 5d076f3340b16c8cd884a29c395e97a9ef4e2ce8 verde

## Achados
- A1 (recomendado) bin/forge-check:1569 · `corte_do_intervalo` manda o arquivo de código sem contagem (151) ao `-U0`, que no binário ou `-diff` não traz `@@`; o corte sugerido omite o arquivo e soma menos que o total da recusa. Cartão: listar o arquivo inteiro como unidade.

## Parecer
Aprovado.

- Só endurece (H1, `R-REVIEW`): fora do código, o `continue` vem antes de qualquer soma, logo binário fora do código segue em 0 (teste `test_binario_fora_do_codigo_fica_fora_e_no_codigo_passa_do_teto`, `assets/logo.png` com `bin/app` 3 dá 3; e o caso de `test_so_codigo_conta_e_binario_fica_fora` trocou `bin/imagem`, que é código pelo `e_codigo`, por `assets/logo.png`, mantendo 151). Código com dois números soma igual a antes; código com `-` em qualquer lado passa de 0 a 151. Nenhum caminho baixa a contagem. Os três chamadores (`cmd_pronto`, `pr`, `tamanho_na_abertura`) herdam o endurecimento; o rótulo `[afrouxa-regra: ...]` no título é o destaque exigido para controle tocado.
- Abuso coberto de ponta a ponta: `test_codigo_marcado_sem_diff_no_gitattributes_recusa` (`bin/app -diff`, 400 linhas) recusa e passa só com `teto: excedido`.
- Mutantes: `v048-tamanho-numstat-binario.json` declara uma guarda por linha mudada (29, 31 nos dois lados do `and`, 34, 12); rodei `bin/forge-mutante --processos 1`: M1 a M5 morrem (M2 e M3 por erro, `int("-")` sob o mutante, o que vale como morte). `--cobertura --base 223f4d83`: linhas 29 e 31 cobertas.
- Ajuste fora do brief em `tests/mutantes/v0474-h1-ferramenta.json` (M1, M2): necessário, pois o `de` antigo (`if e_codigo(nome) and mais.isdigit() ...`) não existe mais na fonte e o mutante deixaria de aplicar. Não afrouxa: os dois seguem apontando a guarda do código e morrem no mesmo teste do H1 (rodei: M1 a M7 e M17 morrem). O M1 dele ficou idêntico ao M1 da spec nova (redundância sem custo de correção, sem achado).
- Testes afetados: `python3 -m unittest tests.test_forge_tamanho` 43 OK. A suíte inteira: CI do PR verde no `commit:` (fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam parecer e rótulo).
- Fragmento `changelog.d/v048-tamanho-numstat-binario.md` presente; commits em Conventional Commits em português.
