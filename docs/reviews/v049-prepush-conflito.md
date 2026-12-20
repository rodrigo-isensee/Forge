---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-conflito
commit: df629bbb7c115debac8971a3159bc5c78bb15351
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (PR 1619, E1.3066 com o escopo da E1.3082)

1.ª rodada (E1.3083), diff `4b9cdc02..df629bbb`: 6 arquivos, 4 commits.

## Achados
- A1 (recomendado) docs/propostas/v049-prepush-conflito.patch:18 · o `git merge-tree --write-tree` grava a árvore mesclada no banco de objetos a cada envio de branch; objetos soltos que o gc limpa, sem efeito no veredito. Ao aplicar, avaliar se basta o código de saída (custo baixo, fica registrado).

## Parecer
Aprovado.

- **Pedido (E1.3066, corte 1 "avisar"):** o trecho `conflito_com_develop` no patch faz o que o cartão pede: só `refs/heads/`, saída 1 do `git merge-tree` avisa uma vez com o texto exato e o envio segue com 0; sem `origin/develop`, erro do merge-tree (históricos sem base comum, git antigo) e tag ficam calados. O `.githooks/pre-push` é do dono: a entrega é proposta em `docs/propostas/`, o que o histórico do pedido registra; nada no hook em vigor muda.
- **Leitura do trecho:** `envios` guarda `local_sha remote_sha remote_ref` (`.githooks/pre-push:142`), e o `read -r ponta _ ref` lê nessa ordem; `base_dev` vem da linha 272, antes do ponto de inserção. O patch aplica na base (`git apply --check` ok) e o hook remendado passa no `shellcheck -s bash`, como o de hoje.
- **Escopo da E1.3082:** `bin/forge-testes:311` liga o patch ao teste novo (exigência do `test_testes_tocados`) e `tests/test_reval_delta.py:142` sobe a citação conhecida de `bin/forge-testes` para `docs/propostas/` de 1 para 2, pela linha nova do mapa. Nada fora da lista.
- **Afrouxamento real:** não há. O aviso não recusa nem pula nada, e o hook em vigor não muda; a citação conhecida passa a contar a linha nova, e qualquer outra citação nova a `docs/propostas/` continua reprovando o teste.
- **Testes e mutantes:** 5 casos em `tests/test_prepush_conflito.py`, com ambiente limpo e repositório descartável, e o vermelho na base (o hook de hoje fica calado no conflito). Rodei o módulo local: 5 ok em 1,6 s. Cada guarda do trecho tem mutante em `tests/mutantes/v049-prepush-conflito-aviso.json` (a base vazia, o filtro de branch, a saída real do merge-tree, a saída 1 e o aviso), com teste do ramo de falha. A mutação local foi recusada pela carga da máquina (load1/nproc 1,00 no teto 0,75); cito o check `mutação (specs do diff)` verde no head.
- **Tamanho (H1):** 18 linhas de shell no patch e 1 no mapa, um comportamento só.
- **Commits:** Conventional Commits em português, um por mudança coerente; fragmento em `changelog.d/`.

- ci: df629bbb7c115debac8971a3159bc5c78bb15351 verde
run 50630587373 (headSha df629bbb, success); todos os checks verdes, só `bateria (espera parecer)` pendente, que espera este parecer.
