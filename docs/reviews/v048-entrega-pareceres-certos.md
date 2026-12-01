---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-pareceres-certos
commit: c41ea54fd079e2555d82a4e435a62f67cae08913
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048

Review do PR 1099 (E14.1052; revalidação da volta 1, E14.1063; revalidação da volta 2, E14.1114), só o diff contra a `develop` (Base-sha e71f97ba..c41ea54f): `bin/forge-check` (`linhas_de_entrega`, `parecer_ancorado`, `parecer_sem_peso`, `reprovado_na_branch`), testes em `tests/test_conferencia_dois_pedidos.py`, mutantes em `tests/mutantes/v048-entrega-pareceres-certos{,-2,-3,-4}.json`, mutantes antigos realinhados e o fragmento `changelog.d/v048-entrega-pareceres-certos.md`.

## Achados
- A2 (recomendado) bin/forge-check:3499 · `reprovado_na_branch` recusa a volta legítima de um portão não exigido (reprovado num brief, aprovado no brief novo) sem registro de autoria; na volta 2 o alcance cresceu: qualquer reprovado da pasta com a mesma `branch:` e `pedido:` aceito. Falha fechada; vira cartão.

## Revalidação (volta 2)
Delta lido: `forge-check parecer delta docs/reviews/v048-entrega-pareceres-certos.md`, intervalo ea4d494b..c41ea54f; no domínio `bin/forge-check`, `tests/test_conferencia_dois_pedidos.py`, `tests/mutantes/v048-entrega-pareceres-certos-3.json` e `tests/mutantes/v048-entrega-pareceres-certos-4.json`.

- **`reprovado_na_branch` lê a pasta do portão** (bin/forge-check:3464). O `rev-list --full-history` agora é sobre `PASTA_E_REGRA[tipo][0]/` (com subpastas), o `git grep -l -F reprovado` nos commits da lista limita o que se lê, e cada versão só conta com `branch:` igual, `pedido:` em `aceitos` (o slug e os pedidos do par, 3499) e `parecer: reprovado`. Falha fechada mantida: `rev-list` com erro, `grep` com código acima de 1 (o 1 é "nada achado") e `show` com erro contam como reprovado. A versão apagada segue lida pelo commit que a criou (sonda S6).
- **Testes.** `test_reprovado_apagado_sob_aprovado_de_outro_nome_segue_fora` (S6), `test_git_grep_ou_show_que_falha_conta_como_reprovado`, `test_intervalo_sem_parecer_nao_e_reprovado`, `test_texto_sem_frontmatter_que_cita_reprovado_nao_conta` e `test_reprovado_de_outra_branch_ou_de_outro_pedido_nao_conta` cobrem cada ramo novo, pelo comportamento.
- **Mutantes.** EPC-M18 e M19 realinhados às linhas novas (M19 ganhou o teste da S6); EPC-M23 a M26 novos, um por guarda nova (3474, 3478, 3479 duas vezes). Não há EPC-M22 (só um salto na numeração). Nenhum afrouxa.
- **Intervalo vazio.** Sem commit na pasta, o `git grep` roda sem revisão e lê a árvore de trabalho; o `git show <caminho>` devolve o commit, sem frontmatter, e o resultado é `False`. Sondei com o arquivo presente e apagado da árvore: `False` nos dois. No uso real o aprovado do head está no intervalo, então a lista não fica vazia; não é achado.
- **Fora do meu domínio, citado:** o parecer de segurança da volta 2 (docs/security/v048-entrega-pareceres-certos.md, commit 396a7fd0) reprova com A3 aberto por outro caminho, o `parecer_ancorado` (3457, chamado em 3791), que não consulta o `reprovado_na_branch` (sondas S7 e S8). Não refaço; a correção volta ao autor e o delta dela será relido aqui.

## Parecer
Aprovado no meu domínio: o delta faz o que diz, sem afrouxar nada, com teste de comportamento e mutante por guarda. O merge segue bloqueado pelo reprovado da segurança (A3).

Rodei (no head c41ea54f, cópia própria):
- `python3 -m unittest tests.test_conferencia_dois_pedidos`: "Ran 44 tests in 86.307s · OK".
- `bin/forge-mutante --processos 1 --base ea4d494b... tests/mutantes/v048-entrega-pareceres-certos-3.json ...-4.json`: EPC-M17, M18, M19, M20, M21, M23, M24, M25 e M26 "morreu" (o M26 por erro do teste declarado sob o mutante), rc 0.
- `bin/forge-mutante --cobertura --base ea4d494b...`: toda linha de guarda mudada "coberta" (3474, 3478, 3479, 3499).

CI (`gh pr checks 1099` e `gh run view 46677231986`, run do head c41ea54f, conclusão success): verdes as 10 partes da suíte (3.12), `teto de pulados (python 3.12)`, `bateria (python 3.14)`, `bateria (passos)`, `bateria (verificações longas)`, `bateria (pareceres)`, `bateria (espera parecer)`, `instalação (python 3.14)` e `árvore já provada na develop`. O run do descendente 396a7fd0 (só o parecer de segurança) tem `bateria` e `bateria (pareceres)` vermelhos, o efeito do parecer reprovado, fora do G3.

- ci: c41ea54fd079e2555d82a4e435a62f67cae08913 verde
