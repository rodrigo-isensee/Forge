---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-quotepath-node-react
commit: 53755760a1ee83b5ec4b3783a91e7dcc1ac4da0a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.140, PR 1172, cartão I-151)

Review de código do PR 1172 (entrega E1.134) no head 53755760, por instância diferente da do autor, numa cópia própria (`forge-copia clone ... --revisao`).

## Sondas

## Parecer
**Aprovado.**

- ci: 53755760a1ee83b5ec4b3783a91e7dcc1ac4da0a verde

CI lido em `gh pr checks 1172` (rc=0) no head: suíte 10/10, instalação, verificações longas, passos, catraca (conferência) e teto de pulados verdes; os `skipping` são os jobs de push na develop.

O que foi conferido:
- **As 9 chamadas:** a linha `Pronto rápido:` de `stacks/node-react/pronto.md:7` tinha 9 `git diff` na base 0f9229e8; no head tem 9 `git -c core.quotePath=false diff` e 0 `git diff` sem a opção (contado por `grep -o` na linha). O comando continua sem aspa simples nem crase.
- **Falha fechada mantida:** o `set -e; git -c core.quotePath=false diff ... >/dev/null;` segue em primeiro; o mutante M3 da spec `v048-pronto-falha-fechado` foi atualizado para o texto novo e morre (`ProntoFalhaFechado.test_git_diff_que_falha_barra_sem_rodar_ferramenta`).
- **Git falso do `test_prepush_k152` (checklist 12):** o falso antigo só falhava com `$1 = diff`; com a opção antes do subcomando ele deixaria o `git diff` passar e o teste de falha fechada ficaria verde sem conferir nada. O novo percorre todos os argumentos e sai 128 em qualquer `diff`; nenhuma outra chamada do comando (`merge-base`, `hash-object`, `log`) leva `diff` como argumento, então ele não falha a mais. Mesma regra do script.
- **Teste novo:** `tests/test_node_react_quotepath.py` liga `core.quotePath=true` no projeto, para o `-c` do comando ser o que decide, e confere a lista exata dada ao eslint (`./src/ação.ts`) e ao prettier (`./docs/método.md ./src/ação.ts`), cobrindo o caso do cartão (`.md` acentuado). Reaproveita a `ProjetoComBase` importando o módulo, sem rodar os testes de lá de novo.
- **Mutantes:** M1 (lista do eslint) e M2 (lista do prettier) de `tests/mutantes/v049-quotepath-node-react.json` morrem; os 8 da `v048-pronto-falha-fechado` (M3, M7 e M8 com o texto novo) também. As chamadas que só testam lista vazia ou não vazia não ganharam mutante, e não precisam: o `-c` não muda se a lista é vazia.
- **Documentação e changelog:** o parágrafo "Só o que mudou" explica a opção e o limite (aspa, barra invertida, tabulação e quebra de linha seguem entre aspas e a ferramenta barra: falha fechada); fragmento em `changelog.d/v049-quotepath-node-react.md`.
- **Tamanho (H1):** 1 linha de código mudada (a do comando), um comportamento só.
- **Escopo:** só a stack node-react, como pede a E1.134. A stack python (`stacks/python/pronto.md:7`) tem o mesmo `git diff` sem a opção; fica fora deste item e segue como cartão.
