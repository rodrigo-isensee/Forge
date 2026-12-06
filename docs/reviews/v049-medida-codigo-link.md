---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-medida-codigo-link
commit: 14d4784659013526a4dc6fbc949d812848ffbb90
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1274, MEDIDA-DE-CODIGO-ESCAPA, E1.681)

Rodada 1 sobre `b190a739..14d47846` (4 commits: ataque, correção, mutantes, specs antigas).

- ci: 14d4784659013526a4dc6fbc949d812848ffbb90 verde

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
- A3 (recomendado) bin/forge-check:1565 · `modos=True` em tamanho_do_pr, tamanho_na_volta e na medida da marca (bin/forge-fechar:1883) não tem teste que caia com `modos=False`; só abertura, pronto e catraca provam o ramo. Cartão para um teste de link por ponto.

## Parecer
Aprovado. A correção fecha as três fugas do I-146 (link, extensão estranha em `bin/` e `scripts/`, gitlink) com falha fechada no `--raw`, sem afrouxar o que já contava; testes de ataque caem na base e passam no head, 10 mutantes mortos, as 5 specs antigas só acompanham o texto da linha. A1 a A3 são recomendações (cartões nas ideias depois do merge), nenhuma devolve o item.
