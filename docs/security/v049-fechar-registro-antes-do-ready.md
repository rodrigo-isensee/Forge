---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-registro-antes-do-ready
commit: 44160e30bc3b53fa48b8e9933a783f4f35b186ea
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2435, PR 1541, FECHAR-REGISTRO-ANTES-DO-READY)

Gatilhos: controle do Forge (prova do `bin/forge-fechar` no passo 6, o `gh pr ready` do rascunho), spec de mutantes do pedido.

- ci: 44160e30bc3b53fa48b8e9933a783f4f35b186ea verde

Check-runs do Revisar-sha (API de commits): suíte 10/10, bateria (passos, pareceres, python 3.14, verificações longas, suíte verde falta parecer), instalação, mutação (lista das specs e specs do diff `tests/mutantes/v049-fechar-diz-pronto.json`), teto de pulados, árvore já provada, catraca e catraca (conferência) concluídos e verdes; os de push na develop, pulados. O head atual soma só pareceres em `docs/qa/` e `docs/reviews/`.

## Escopo conferido
Diff `b6ae261d..44160e30`: 3 arquivos, nenhum em `bin/`, `hooks/` ou workflow; nenhum teste existente perde asserção, e a spec de mutantes só ganha o M3 (M1 e M2 intactos).
- O teste novo (`tests/test_fechar_rascunho.py:46`) não afrouxa a prova do fechar: embrulha o `gh` falso com o caminho entre `shlex.quote`, faz `exec` do falso original (registro das chamadas e estado iguais), exige `returncode 0`, uma marca só de `pr ready`, uma linha de registro só e a linha antes da marca. Não há `skip`, variável de ambiente que decida o que testa nem rede.
- A ordem das linhas é a real: o `echo` do registro (`bin/forge-fechar:2751`) é builtin, sem buffer, e o `gh` filho herda o mesmo stdout.
- M3: o texto `de` aparece uma vez em `bin/forge-fechar` (2751-2752), e a troca de ordem mata o teste novo. O `forge-mutante` local não rodou (semáforo da máquina acima do teto); apliquei o M3 à mão numa cópia local do Revisar-sha: `test_registro_do_pronto_sai_antes_do_gh_pr_ready` falha (FAILED failures=1, 5 testes). Sem o mutante, `tests.test_fechar_rascunho`: 5 testes, OK.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `tests.test_fechar_rascunho` no Revisar-sha, M3 aplicado à mão em cópia local, check-runs do Revisar-sha pela API. Faltou: `forge-mutante` local (semáforo da máquina acima do teto; o job `mutação (specs do diff)` do CI cobre).
