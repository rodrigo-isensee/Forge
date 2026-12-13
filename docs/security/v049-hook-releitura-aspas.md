---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-hook-releitura-aspas
commit: f6aca3d686ec127ec521e83d147d257411d97e81
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049, PR 1441, revalidação (E1.1903)

Gatilhos: hook de conformidade (analisador de comando, R-MAIN, R-VERIFY, R-CONFORMIDADE).

- ci: f6aca3d686ec127ec521e83d147d257411d97e81 verde (run 49162328564, `headSha` igual ao head; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes)

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 0 · informativa 0.

Delta lido (`forge-check parecer delta`, 6ec29155..f6aca3d6, sem a base): no domínio, `hooks/conformidade.py` (:687 troca `'` e `"` de fora dos `$(…)`; :2932 chama a troca quando a palavra tem qualquer aspa; docstring) e `bin/forge-testes` (merge da develop); fora do domínio, o teste, os mutantes, a prova de custo do corpus e o fragmento do changelog. Head do PR conferido antes de começar: f6aca3d6, sem código novo.

Achados anteriores: A1 (bloqueante, aspa dupla escapada) corrigido em `hooks/conformidade.py:687` e `:2932`; S1 a S4 somadas a `ESCONDIDOS` em `tests/test_hook_releitura_aspas.py` com o oráculo do bash, e o legítimo com `\"` em `LEGITIMOS`.

## Achados

## Sondas

## Detalhe dos achados
Nenhum achado novo. Resultado dos ataques do brief, cada forma com quatro cargas (push na develop, `commit --no-verify`, `push --force`, `rm -rf .git`) no hook do head, e o bash com sentinela no lugar da carga como oráculo:
1. **S1 a S4 do A1 refeitas:** `echo "\"$(P)\""`, `echo "\"'$(P)'\""`, `git commit --allow-empty -m "fix: \"'$(P)'\" ok"`, `x="\"'$(P)'\""`: o bash roda a carga e o hook recusa (rc 2) as quatro, com as quatro cargas. Fechado.
2. **Variantes (36 formas, 0 furos):** `\"` dentro de substituição aninhada (`"$(echo "\"$(P)\"")"`, dois níveis), fora dela depois de `$(…)` anterior (`"$(true)\"$(P)\""`, `"$(echo \")\")\"$(P)\""`, `"$(echo "\")")\"$(P)\""`, `"$(echo "(")\"$(P)\""`), misturada com aspa simples (`"'\"$(P)\"'"`, `"\"'\"$(P)\"'\""`, `"'\"'$(P)'\"'"`), no fim e no começo da palavra (`"\"$(P)"`, `"$(P)\""`, `a"\"$(P)"`, `"x\""$(P)`), repetida (`\"\"` e `\"\"\"` dos dois lados, `\\\"`), sem aspas de fora (`\"$(P)\"`, `\"\'$(P)\'\"`, `x=\"$(P)\"`), em `${x:-\"$(P)\"}`, `$"\"$(P)\""`, crase, `$(( ))`, pipe e `&&`: todas recusadas com as quatro cargas. `"\"<(P)\""` libera, e o bash não roda (correto). Legítimos com `\"` e substituição inofensiva (`$(true)`, `$(date +%F)`, `$(pwd)`) seguem livres e a sentinela não roda.
3. **Merge da develop em `bin/forge-testes`:** `RODAM_OS_HOOKS` ganhou `test_pq_sem_variavel_skills` e não perdeu nenhum nome (comparado por conjunto contra 98933ac6 e contra a develop); `test_hook_releitura_aspas` e `test_hook_conformidade_furos` seguem na lista. Nenhum teste de hook saiu da rodada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, sondas locais no hook do head numa pasta temporária com oráculo do bash por sentinela (sem rede, sem repositório real). Prova completa da suíte: o CI do head (decisão do dono de 13/12), sem suíte local.
