---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-espera-relogio
commit: 2fdbab2cf52e529c12aa4a2b3ac34fdb171465a2
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v049, PR 1162 (espera do pesado pelo relógio, E1.27)

## Achados
- A1 (bloqueante) hooks/pesado.py:336 · `texto_do_c` sai com None em toda palavra que não começa com `-`, então o `"+o"` de OPCOES_COM_ARGUMENTO_DA_CASCA (linha 52) nunca é lido: `bash +o posix -c "bin/forge-mutante x.json"` sai leve e roda sem a vez (S1). Aceite `+` na guarda ou tire o `+o`, com caso no teste.
- A2 (recomendado) hooks/pesado.py:339 · `texto_do_c` lê as palavras já em minúsculas: `-C` (noclobber) vira `-c`, o texto passa a ser a palavra seguinte e `bash -C -c "bin/forge-mutante x.json"` sai leve. Já escapava antes do diff (o `in ("-c", "-lc")` também lia minúsculas); cartão, com a caixa original como no `originais` do python.
- A3 (recomendado) tests/mutantes/v049-pesado-espera-relogio-2.json:1 · M4 e M5 repetem a linha de M8 e M7 do primeiro arquivo (o `return j + 1 if` e o `j += 2 if ... CASCA`); um mutante por linha basta, e o espaço vale para a guarda do A1.

## Sondas
- S1 · `pesado.pesado('bash +o posix -c "bin/forge-mutante x.json"', pesado.PESADOS_DO_FORGE)` no head 2fdbab2c · espera: True (o `+o` está na lista de opções com argumento da casca) · obtido: False

## Parecer
Reprovado por A1. O resto do diff está correto e no escopo de E1.12: o prazo pelo `time.monotonic` com `prazo_s()` limitado a `TIMEOUT_DO_HOOK_S - MARGEM_S` (270 s contra os 300 s do `hooks.json`, amarrados por `test_o_espelho_do_timeout_e_o_do_hooks_json`); o laço roda ao menos uma volta, então `vivas`, `trava` e `agora` existem na recusa; `-W`/`-X` pulam o argumento pela caixa original, e `originais` tem o mesmo tamanho de `palavras` (a regex de atribuição de `_comum.depois_das_atribuicoes` aceita as duas caixas). Comentários que diziam "nunca recusa" corrigidos. Tamanho: cerca de 40 linhas de código em `hooks/pesado.py` e 1 em `bin/forge-testes`, dentro do H1.

O A1 é defeito do código novo: o diff declara o `+o` como opção da casca que leva argumento, e a guarda da linha 336 o torna inalcançável. Pelo pedido (E1.29), a grafia nova da casca não pode rodar o pesado sem a vez. As outras formas sondadas pesam como devem: `-ec`, `-o pipefail -c`, `--rcfile /dev/null -c`, `-O extglob -c` e `python3 -W ignore`.

Guardas do diff: cada linha de guarda mudada tem mutante declarado (`v049-pesado-espera-relogio.json` e `-2.json`, mais o M1 de `v0442-pesado.json` e o PF-M6 de `v048-pesado-fila-real.json`, atualizados). Não rodei a mutação: a carga ficou acima de 8 (`/proc/loadavg` em 10,77 e 11,53), e o parecer já reprova. Não rerrodei a suíte, que o CI cobre.

- ci: 2fdbab2cf52e529c12aa4a2b3ac34fdb171465a2 verde
