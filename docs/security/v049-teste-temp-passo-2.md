---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-temp-passo-2
commit: cf92ca1bc7c30fccfc3bc88291da19d03b3c17f6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049-teste-temp-passo-2

Escopo: E1.1113, PR 1351, código no head cf92ca1b (delta desde a base 684ba709: `tests/modelo_git.py`, `tests/test_teste_temp_fora_da_copia.py`, `tests/mutantes/v049-teste-temp-passo-2.json`, fragmento de changelog). Revisão estática em cópia própria.

- ci: cf92ca1bc7c30fccfc3bc88291da19d03b3c17f6 verde

## Gatilhos
Gatilhos: suporte de teste compartilhado importado por testes de controle (`tests/modelo_git.py`, carregado por `tests/test_hooks.py` e `tests/test_forge.py`).

## Resumo
- Fora da cópia (o CI): `desviar_temporarios_da_copia` (`tests/modelo_git.py:36-48`) devolve antes de qualquer escrita; o único efeito é o `tempfile.gettempdir()` fixar em cache o valor que já fixaria na primeira chamada. Nenhum teste muda o `TMPDIR` do próprio processo depois da carga (busca por `tempfile.tempdir` e atribuição a `os.environ["TMPDIR"]` em `tests/`, `bin/`, `hooks/`: só a nova linha). Sonda: com `TMPDIR` fora, `tempfile.tempdir` e `TMPDIR` saem iguais ao de entrada; `test_a3` prova o mesmo.
- Escrita em lugar indevido: não. A base é a mesma de `pasta_temporaria_base` (já revisada no PR 1349), que resolve links e recusa a cópia e suas subpastas (`test_a1`, `test_a2`, `test_a4` por link). `mkdtemp` segue criando pasta exclusiva 0700.
- Testes de controle (hooks, catraca): no CI nada muda. No sandbox, com `TMPDIR` na cópia, os filhos herdam a base de fora; nenhuma asserção, lista ou limite foi tocado. O guarda `pasta_fora_do_clone` (`tests/test_forge.py:727-733`) deixa de disparar porque a causa some, não porque foi afrouxado.
- Regra afrouxada: nenhuma. Nada em `invariantes`, hooks, `conformidade.json`, regras ou workflows mudou; o teste do M7 do PR 1349 zera o desvio no próprio filho e segue medindo `pasta_temporaria_base` com `TMPDIR` na raiz.

## Achados
- A1 (recomendado) tests/modelo_git.py:29 · não explorável: é o A1 do parecer do PR 1349, agora com alcance maior (todo mkdtemp sem dir do processo); no sandbox a base cai em ~/.forge-contrib/wt, e test_raiz_de_estado_no_clone_do_forge segue vermelho (falha fechada). Cartão já aberto.

## Detalhe dos achados
A1 · evidência: com `TMPDIR=<raiz da cópia>`, a carga de `modelo_git` pôs `tempfile.tempdir` e `TMPDIR` em `/workspaces/.forge-contrib/wt`; `tests.test_hooks.Hooks.test_raiz_de_estado_no_clone_do_forge` falha nesse cenário, como no PR 1349. Há uma pasta `forge-modelos-*` solta lá de antes desta revisão. Caminho de ataque: nenhum (sem atacante; o efeito é teste vermelho, não verde). Correção mínima: a do cartão do PR 1349 (recusar, na candidata final, pasta dentro de repositório git ou de `~/.forge-contrib`). Esforço: P. Dono: o autor da branch.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Testes rodados um por vez (`FORGE_SUITE_PROCS=1`): `tests.test_teste_temp_fora_da_copia` (13 testes, OK). Suíte inteira: CI do PR 1351, todos os checks verdes, menos o que espera este parecer. Varreduras de segredo e dependência não se aplicam ao delta (só testes).
