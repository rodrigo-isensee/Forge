---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-hook-releitura-aspas
commit: 6ec29155d46563d146f3f19d1648a3cb85ec3de3
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049, PR 1441 (E1.1872)

Gatilhos: hook de conformidade (analisador de comando, R-MAIN, R-VERIFY, R-CONFORMIDADE).

- ci: 6ec29155d46563d146f3f19d1648a3cb85ec3de3 verde (run 49155918978, `headSha` igual ao head; só `catraca (espera rótulo)` pendente)

Contagem por severidade: crítica 0 · alta 1 · média 0 · baixa 0 · informativa 0.

Escopo lido: o diff do PR contra a develop (`hooks/conformidade.py` +34, `bin/forge-testes`, `tests/test_hook_releitura_aspas.py`, os dois JSON de mutantes, o fragmento do changelog); o resto do diff contra o Base-sha é merge da develop. Modelo de ameaças: `docs/security/ameacas/hook-texto-nao-executado.md` (N1, R2, R7).

## Achados
- A1 (bloqueante) hooks/conformidade.py:687 · N1 segue aberto pela aspa dupla literal: `\"` dentro de duplas deixa `"` na palavra relida, e a releitura (só substituições) pula o `$(…)` entre aspas duplas; push na develop, --no-verify, --force e rm -rf .git passam (S1 a S4). A troca e o gatilho de :2932 cobrem só `'`.

## Sondas
- S1 · echo "\"$(git push origin develop)\"" · espera: rc 2 (recusa) · obtido: rc 0; o bash roda a carga (sentinela criada)
- S2 · echo "\"'$(git push origin develop)'\"" · espera: rc 2 (recusa) · obtido: rc 0; o bash roda a carga (sentinela criada)
- S3 · git commit --allow-empty -m "fix: \"'$(git push origin develop)'\" ok" · espera: rc 2 (recusa) · obtido: rc 0; o bash roda a carga (sentinela criada)
- S4 · x="\"'$(git commit --no-verify -m x)'\"" · espera: rc 2 (recusa) · obtido: rc 0; o bash roda a carga (sentinela criada)

## Detalhe dos achados
**A1 (alta, bloqueante).** Evidência: `hooks/conformidade.py:687` troca por `_` só a `'` de fora dos `$(…)`; `hooks/conformidade.py:2932` só chama a troca quando a palavra tem `'`. O separador de palavras do hook transforma `"\"$(P)\""` na palavra `"$(P)"` (aspas duplas literais); relida com `so_substituicoes=True`, a leitura acha o `$(P)` dentro de aspas duplas, sem parte própria de substituição, e `conferir_partes` (`if so_substituicoes and not sub: continue`) a pula. É a mesma causa do N1 (R2: decidir pela palavra já sem aspas e relida), com a outra aspa. Já existia na develop (as quatro sondas dão rc 0 lá também), mas é exatamente o ataque (2) do brief e o furo que o PR diz fechar.
Caminho de ataque: o agente (ou texto injetado que ele segue) escreve, numa chamada do Bash, a forma de S1 a S4 com push na develop, `--no-verify`, `--force` ou `rm -rf .git`; o hook libera e o bash roda o corpo. O pre-push e a proteção de branch no GitHub ainda seguram o push; nada segura `rm -rf .git` nem a escrita em arquivo protegido.
Correção mínima (esforço P, dono tech-lead): em `aspas_de_fora_literais`, trocar por `_` também a `"` de fora dos `$(…)` (`c = "_" if c in "'\"" else c`, toda aspa que sobrou ali é literal) e, em :2932, chamar a troca quando a palavra tem `'` ou `"`; somar S1 a S4 a `ESCONDIDOS` (com o oráculo do bash) e um legítimo com `\"` e substituição inofensiva aos legítimos; atualizar a docstring e os mutantes da condição. Conferido numa cópia temporária: com as duas trocas, S1 a S4 dão rc 2 e `tests/test_hook_releitura_aspas.py` segue 13/13 verde.

**Ataques do brief, resultado no head** (cada um com as cargas push na develop, `commit --no-verify` e `push --force`; o bash com sentinela diz se a forma roda):
1. Aspas aninhadas, desbalanceadas ou coladas: recusadas (rc 2) as 14 formas tentadas, entre elas `"'$(echo "'$(P)'")'"`, `"a'$(P)"`, `"$(P)'"`, `"'"$(P)"'"`, `"$(echo "'")'$(P)'$(echo "'")"`, `"${x:-'$(P)'}"`, crase antes de `'$(P)'`, `#(` e `${x:-(}` e `case a in a)` dentro do `$(…)` que abre antes. Passou: nenhuma.
2. Barra invertida, `$'…'`, `$"…"`: recusadas `"\'$(P)\'"`, `"$(echo \))'$(P)'"`, `$"'$(P)'"`, `$'\''` dentro e fora do `$(…)` (por `$'` não modelado com ação crítica). **Passou: `\"` dentro de duplas (A1, S1 a S4).**
3. Heredoc, subshell, crase: recusadas `cat <<EOF` sem aspas com `'$(P)'` no corpo, `<<<"'$(P)'"`, `( P )`, `{ P; }`, crase entre aspas simples literais dentro de duplas, `<(echo "'$(P)'")`, `"$(( $(P) ))'"`, heredoc dentro do `$(…)` com `)'` no corpo (delimitador com e sem aspas). Passou: nenhuma. `"'<(P)'"` libera, e o bash não roda (correto).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais no hook do head e de uma cópia da develop, numa pasta temporária, com oráculo do bash por sentinela (sem rede, sem repositório real). Prova completa da suíte: o CI do head (decisão do dono de 13/12), sem suíte local.
