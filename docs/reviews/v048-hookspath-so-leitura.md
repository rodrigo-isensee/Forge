---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-hookspath-so-leitura
commit: d40d89d283c4e55346a639de425fbf1802457ca8
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (E14.1302, PR 1129, revalidação da volta 1 no head d40d89d2)

Escopo lido (H3): só o delta de `forge-check parecer delta docs/reviews/v048-hookspath-so-leitura.md`, intervalo `a915648e..d40d89d2`, no domínio: `hooks/conformidade.py`, `tests/mutantes/v048-hookspath-so-leitura.json`, `tests/test_hookspath_so_leitura.py`. A 1ª rodada (head a915648e) reprovou pelo A1.

## Verificação
- ci: d40d89d283c4e55346a639de425fbf1802457ca8 verde
- Fonte do CI: `gh pr checks 1129` com o head d40d89d2 · todos `pass` (suíte 1/10 a 10/10, instalação, passos, verificações longas, catraca); `gh run list --commit d40d89d2` · CI, Catraca e Obsoletas `completed success`.
- Teste do diff, à mão: `python3 -m unittest tests.test_hookspath_so_leitura` · 9 testes, OK.
- Mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v048-hookspath-so-leitura.json` · M1 a M7 morreram (linhas 1601, 1602, 1603, 1604, 1605, 3153, 3155).
- Cobertura das guardas: `bin/forge-mutante --cobertura --base origin/develop` · `sem mutante · hooks/conformidade.py:1599 · nome_do_arquivo`; as demais linhas cobertas.

## Leitura do delta (checklist)
1. A1 corrigido: `config_so_le` pula a palavra seguinte a `-f`/`--file` sem `=` (linhas 1599 a 1603); `--file=x` segue contado pelo nome, e a forma agrupada (`-lf`) segue fora da lista e recusada.
2. Testes de recusa: `-f --get`, `--file --get`, `-f --list`, `-f -l` (com `-C .git`) e `-f --get-regexp` recusam (rc 2); controles `-f --show-origin --get` e `-f .git/config -l` passam, junto das leituras da 1ª rodada.
3. Sonda S2 do review em teste: com o link `--get` para `.git/config`, o hook recusa e a chave do repositório fica intacta. Sonda S3 da segurança em git real: o git grava o arquivo `-l` e o `include.path` o lê; o hook recusa o comando.
4. Mutantes: M5 e M6 realinhados ao laço novo e M7 para o pulo (`nome_do_arquivo = False` morre). Falta o mutante da linha 1599 (A2).
9. Commits: `fix(hooks)` e `fix(tests)`, coerentes.

## Achados
- A2 (bloqueante) hooks/conformidade.py:1599 · a guarda nova `if nome_do_arquivo:` não tem mutante declarado (`forge-mutante --cobertura --base origin/develop`: `sem mutante`). Declare M8 (`if nome_do_arquivo:` para `if False:`) em tests/mutantes/v048-hookspath-so-leitura.json; sondado, morre pelo teste existente.

## Sondas
- S4 · spec só com `if nome_do_arquivo:` trocado por `if False:` e o teste `test_valor_de_f_e_file_nao_conta_como_leitura`, `bin/forge-mutante --processos 1` · espera: morreu · obtido: `M8 · morreu · hooks/conformidade.py:1599`

## Parecer
Reprovado. O A1 está corrigido, com recusa das três formas, controles e as sondas S2 e S3 em teste, e M1 a M7 morrem; falta só o mutante declarado da guarda nova da linha 1599 (A2). hooks/conformidade.py:1599 · guarda sem mutante · declare M8 no JSON do pedido · severidade: bloqueia.
